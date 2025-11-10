# PayPal Integration Setup Guide

## Quick Setup

To enable PayPal payments, you need to add your PayPal credentials to your `.env` file.

### Step 1: Get PayPal Sandbox Credentials

1. Go to [PayPal Developer Dashboard](https://developer.paypal.com/)
2. Log in with your PayPal account
3. Navigate to **Dashboard** → **My Apps & Credentials**
4. Create a new app or use existing one
5. Copy the **Client ID** and **Secret**

### Step 2: Add Credentials to .env File

Create or edit your `.env` file in the project root and add:

```env
PAYPAL_MODE=sandbox
PAYPAL_CLIENT_ID=your_client_id_here
PAYPAL_CLIENT_SECRET=your_client_secret_here
PAYPAL_REDIRECT_BASE_URL=http://127.0.0.1:5000
```

### Step 3: Test PayPal Payment

1. Start your Flask server
2. Add items to cart
3. Go to checkout
4. Select PayPal as payment method
5. Click "Place Order"
6. You should be redirected to PayPal sandbox

### Step 4: Test with Sandbox Account

PayPal will provide test accounts:
- **Personal Account**: Use for testing buyer experience
- **Business Account**: Use for testing merchant experience

## Troubleshooting

### Error: "PayPal credentials not configured"

**Solution**: Make sure you've added `PAYPAL_CLIENT_ID` and `PAYPAL_CLIENT_SECRET` to your `.env` file.

### Error: "Failed to get PayPal access token"

**Possible causes**:
- Invalid credentials
- Network connectivity issues
- PayPal API is down

**Solution**: 
- Verify your credentials are correct
- Check your internet connection
- Try again in a few moments

### Error: "No approval URL found in PayPal order"

**Solution**: This usually means PayPal order creation failed. Check the server logs for detailed error messages.

### Nothing happens when clicking "Place Order"

**Check**:
1. Open browser DevTools (F12) → Console tab
2. Check for JavaScript errors
3. Check Network tab for failed requests
4. Check server terminal for error messages

## Production Setup

When ready for production:

1. Change `PAYPAL_MODE=live` in `.env`
2. Get **Live** credentials from PayPal Developer Dashboard
3. Update `PAYPAL_CLIENT_ID` and `PAYPAL_CLIENT_SECRET` with live credentials
4. Update `PAYPAL_REDIRECT_BASE_URL` to your production domain

## Features

- ✅ One-time PayPal Checkout payments
- ✅ Save PayPal for future purchases (checkbox option)
- ✅ Automatic payment capture after approval
- ✅ Order status updates after payment

## Support

If you encounter issues:
1. Check server logs for detailed error messages
2. Verify `.env` file has correct credentials
3. Test with PayPal sandbox first before going live

