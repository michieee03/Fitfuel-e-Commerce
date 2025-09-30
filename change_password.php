<?php
if (session_status() === PHP_SESSION_NONE) { session_start(); }
require_once 'customer_auth_check.php';
require_once 'config/database.php';

$user_id = (int)($_SESSION['user_id'] ?? 0);

function h($v){ return htmlspecialchars((string)$v, ENT_QUOTES, 'UTF-8'); }
function active_link($f){
  $c = basename(parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH));
  return $c === $f ? 'text-emerald-600 font-semibold' : 'hover:text-emerald-600';
}

$pdo = getDBConnection();
$alert = ['type'=>'','msg'=>''];

/* Work out which password column the table has */
$cols = $pdo->query("
  SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS
  WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'users'
")->fetchAll(PDO::FETCH_COLUMN);

$has_password_hash = in_array('password_hash', (array)$cols, true);
$has_password_col  = in_array('password', (array)$cols, true);
$pw_col = $has_password_hash ? 'password_hash' : ($has_password_col ? 'password' : null);

/* Fetch user (also used by sidebar) */
$st = $pdo->prepare("SELECT user_id, username, profile_picture, ".($pw_col ? $pw_col : "'' AS password_hash")." AS pw FROM users WHERE user_id=?");
$st->execute([$user_id]);
$user = $st->fetch(PDO::FETCH_ASSOC);
if (!$user) { $user = ['username'=>'','profile_picture'=>null,'pw'=>'']; }

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
  try {
    if (!$pw_col) {
      throw new Exception("No password column found on 'users' table.");
    }

    $current = (string)($_POST['current_password'] ?? '');
    $new     = (string)($_POST['new_password'] ?? '');
    $confirm = (string)($_POST['confirm_password'] ?? '');

    if ($new === '' || strlen($new) < 8) {
      throw new Exception('New password must be at least 8 characters.');
    }
    if ($new !== $confirm) {
      throw new Exception('New password confirmation does not match.');
    }

    // Block reusing the same password
    $same_as_current = false;
    if (!empty($user['pw'])) {
      // If stored hash looks like bcrypt/argon, use password_verify
      if (preg_match('/^\$2[aby]\$|\$argon2/i', $user['pw'])) {
        $same_as_current = password_verify($new, $user['pw']);
      } else {
        // Legacy plain/MD5: direct compare (weak, but we’ll migrate)
        $same_as_current = hash_equals($user['pw'], $new) || hash_equals($user['pw'], md5($new));
      }
    }
    if ($same_as_current) {
      throw new Exception('New password must be different from your current password.');
    }

    // Verify current password
    $current_ok = false;
    if (!empty($user['pw'])) {
      if (preg_match('/^\$2[aby]\$|\$argon2/i', $user['pw'])) {
        $current_ok = password_verify($current, $user['pw']);
      } else {
        // Legacy: allow either exact or MD5 match
        $current_ok = hash_equals($user['pw'], $current) || hash_equals($user['pw'], md5($current));
      }
    }
    if (!$current_ok) {
      throw new Exception('Current password is incorrect.');
    }

    // Always write a modern hash going forward
    $new_hash = password_hash($new, PASSWORD_DEFAULT);

    $upd = $pdo->prepare("UPDATE users SET {$pw_col}=? WHERE user_id=?");
    $upd->execute([$new_hash, $user_id]);

    // Refresh $user (for sidebar)
    $st->execute([$user_id]);
    $user = $st->fetch(PDO::FETCH_ASSOC);

    // Optional: rotate session ID after credential change
    session_regenerate_id(true);

    $alert = ['type'=>'success', 'msg'=>'Password updated successfully.'];
  } catch (Exception $e) {
    $alert = ['type'=>'error', 'msg'=>$e->getMessage()];
  }
}
?>
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Change Password - FitFuel</title>
<script src="https://cdn.tailwindcss.com"></script>
<link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
<style>
  .sidebar-title{color:#9ca3af;font-size:.75rem;text-transform:uppercase;margin:.5rem 0}
  .sidebar-link{display:block;margin:.35rem 0}
</style>
</head>
<body class="bg-[#f6f6f6] text-slate-700">
  <nav class="bg-white text-black py-2">
    <div class="container mx-auto px-4 flex justify-end space-x-6 text-sm">
      <a class="hover:text-emerald-400">Review</a>
      <a class="hover:text-emerald-400">Help</a>
      <a href="logout.php" class="hover:text-emerald-400">Logout</a>
    </div>
  </nav>
  <nav class="bg-black py-4">
    <div class="container mx-auto px-4 flex items-center justify-between">
      <a href="index.php"><img src="img/LOGO-Fitfuel.png" width="75" alt=""></a>
      <div class="hidden md:flex items-center space-x-8">
        <a href="index.php" class="text-white hover:text-emerald-600">Home</a>
        <a href="shop.php" class="text-white hover:text-emerald-600">Shop</a>
        <a href="#" class="text-white hover:text-emerald-600">About</a>
        <a href="#" class="text-white hover:text-emerald-600">Contact</a>
      </div>
      <div class="flex items-center space-x-4">
        <a href="cart.php" class="p-2 text-white hover:text-emerald-600"><i class="fas fa-shopping-cart text-xl"></i></a>
        <a href="profile.php" class="p-2 text-white hover:text-emerald-600"><i class="fas fa-user text-xl"></i></a>
      </div>
    </div>
  </nav>

  <div class="container mx-auto px-4 py-8 grid grid-cols-1 md:grid-cols-4 gap-6">
    <?php include __DIR__.'/sidebar.php'; ?>

    <section class="md:col-span-3 bg-white rounded-lg border border-gray-200">
      <div class="p-6 border-b"><h1 class="text-[20px] font-semibold">Change Password</h1></div>

      <?php if($alert['type']==='success'):?>
        <div class="mx-6 mt-4 rounded bg-emerald-50 text-emerald-700 px-4 py-3 border border-emerald-200">
          <?php echo h($alert['msg']); ?>
        </div>
      <?php elseif($alert['type']==='error'):?>
        <div class="mx-6 mt-4 rounded bg-red-50 text-red-700 px-4 py-3 border border-red-200">
          <?php echo h($alert['msg']); ?>
        </div>
      <?php endif;?>

      <form class="p-6 max-w-lg" method="post" autocomplete="off">
        <label class="block mb-3">
          <span class="text-sm text-slate-600">Current Password</span>
          <input type="password" name="current_password" class="w-full border rounded px-3 py-2" required>
        </label>
        <label class="block mb-3">
          <span class="text-sm text-slate-600">New Password</span>
          <input type="password" name="new_password" class="w-full border rounded px-3 py-2" minlength="8" required>
        </label>
        <label class="block mb-4">
          <span class="text-sm text-slate-600">Confirm New Password</span>
          <input type="password" name="confirm_password" class="w-full border rounded px-3 py-2" minlength="8" required>
        </label>
        <button class="bg-emerald-600 hover:bg-emerald-700 text-white px-6 py-2 rounded">Update Password</button>
      </form>
    </section>
    <footer class="bg-slate-800 text-white py-12">
    <div class="container mx-auto px-4 text-center">
      <p>&copy; 2024 FitFuel. All rights reserved.</p>
    </div>
  </footer>
  </div>
</body>
</html>
