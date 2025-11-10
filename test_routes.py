from app import create_app

app = create_app()

print("\n=== REGISTERED ROUTES ===")
for rule in app.url_map.iter_rules():
    print(f"{rule.endpoint:30s} {rule.rule}")
print("\n")

