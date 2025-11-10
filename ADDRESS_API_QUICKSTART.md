# Address API - Quick Start Guide

## 🎯 Overview

A complete RESTful API for managing user shipping addresses in the FitFuel e-commerce platform.

## 🚀 Quick Start

### 1. Test the API Interface
Visit the interactive test console:
```
http://localhost:8000/api-test
```

### 2. Add Address from Checkout Page
The checkout page now uses the API:
```
http://localhost:8000/checkout
```
Click "Add New Address" to test the API in action!

## 📡 API Endpoints Summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/addresses` | Get all user addresses |
| `GET` | `/api/addresses/<id>` | Get specific address |
| `POST` | `/api/addresses` | Create new address |
| `PUT` | `/api/addresses/<id>` | Update address |
| `DELETE` | `/api/addresses/<id>` | Delete address |
| `POST` | `/api/addresses/<id>/set-default` | Set as default |
| `POST` | `/api/addresses/validate` | Validate address data |

## 💡 Quick Examples

### Get All Addresses
```javascript
fetch('/api/addresses')
  .then(r => r.json())
  .then(data => console.log(data));
```

### Create New Address
```javascript
fetch('/api/addresses', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    full_name: "John Doe",
    phone: "09123456789",
    address_line1: "123 Main St",
    address_line2: "Unit 4B",
    city: "Manila",
    province: "Metro Manila",
    postal_code: "1000",
    country: "Philippines",
    is_default: true
  })
})
.then(r => r.json())
.then(data => console.log(data));
```

### Update Address
```javascript
fetch('/api/addresses/1', {
  method: 'PUT',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    city: "Makati"
  })
})
.then(r => r.json())
.then(data => console.log(data));
```

### Delete Address
```javascript
fetch('/api/addresses/1', {
  method: 'DELETE'
})
.then(r => r.json())
.then(data => console.log(data));
```

## 🔒 Authentication

All endpoints require user authentication via Flask-Login session.
Users must be logged in to access the API.

## ✅ Response Format

**Success Response:**
```json
{
  "success": true,
  "message": "Operation successful",
  "data": { ... }
}
```

**Error Response:**
```json
{
  "success": false,
  "message": "Error description"
}
```

## 📋 Required Fields

When creating/updating addresses:

| Field | Type | Required | Min Length |
|-------|------|----------|------------|
| `full_name` | string | Yes | 2 chars |
| `phone` | string | Yes | 10 chars |
| `address_line1` | string | Yes | 5 chars |
| `address_line2` | string | No | - |
| `city` | string | Yes | - |
| `province` | string | Yes | - |
| `postal_code` | string | Yes | 4 chars |
| `country` | string | Yes | - |
| `is_default` | boolean | No | - |

## 🔧 Files Modified/Created

### Backend (API Routes)
- `routes/profile.py` - Added 7 new API endpoints
  - `api_get_addresses()`
  - `api_get_address(address_id)`
  - `api_create_address()`
  - `api_update_address(address_id)`
  - `api_delete_address(address_id)`
  - `api_set_default_address(address_id)`
  - `api_validate_address()`

### Frontend (Integration)
- `templates/checkout.html` - Updated to use API via AJAX
  - Added form ID and field IDs
  - Added error display div
  - Implemented async form submission
  - Added loading states

### Documentation
- `API_DOCUMENTATION.md` - Complete API reference
- `ADDRESS_API_QUICKSTART.md` - This file
- `templates/api_test.html` - Interactive test console

### Routes
- `routes/main.py` - Added `/api-test` route

## 🎨 Features

✅ **RESTful Design** - Standard HTTP methods and status codes  
✅ **JSON Responses** - Consistent response format  
✅ **Validation** - Server-side data validation  
✅ **Error Handling** - Comprehensive error messages  
✅ **Auto-Default** - First address automatically set as default  
✅ **Default Management** - Only one default address at a time  
✅ **User Isolation** - Users can only access their own addresses  
✅ **AJAX Integration** - Seamless frontend integration  
✅ **Loading States** - User feedback during operations  
✅ **Interactive Testing** - Built-in test console  

## 🧪 Testing

### Option 1: Web Interface
Visit `http://localhost:8000/api-test` and use the interactive test console.

### Option 2: Browser Console
Open browser developer tools and run:
```javascript
fetch('/api/addresses').then(r => r.json()).then(console.log)
```

### Option 3: Command Line (curl)
```bash
# Get all addresses
curl http://localhost:8000/api/addresses

# Create address
curl -X POST http://localhost:8000/api/addresses \
  -H "Content-Type: application/json" \
  -d '{"full_name":"Test User","phone":"09123456789","address_line1":"123 Test St","city":"Manila","province":"Metro Manila","postal_code":"1000","country":"Philippines"}'
```

### Option 4: Checkout Page
1. Add items to cart
2. Go to checkout: `http://localhost:8000/checkout`
3. Click "Add New Address"
4. Fill out the form and submit
5. Watch the API in action!

## 📊 API Response Examples

### Get All Addresses (Success)
```json
{
  "success": true,
  "count": 2,
  "addresses": [
    {
      "address_id": 1,
      "full_name": "John Doe",
      "phone": "09123456789",
      "address_line1": "123 Main St",
      "city": "Manila",
      "is_default": true
    }
  ]
}
```

### Create Address (Success)
```json
{
  "success": true,
  "message": "Address created successfully",
  "address": {
    "address_id": 3,
    "full_name": "Jane Doe",
    "is_default": false
  }
}
```

### Validation Error
```json
{
  "success": false,
  "valid": false,
  "errors": [
    "Full name must be at least 2 characters",
    "Please enter a valid phone number"
  ]
}
```

## 🔗 Related Endpoints

The Address API integrates with:
- `/checkout` - Uses API for adding addresses
- `/profile/addresses` - View/manage addresses
- `/cart` - Requires address for checkout

## 📚 Full Documentation

For complete API documentation with all details, see:
**`API_DOCUMENTATION.md`**

## 🆘 Troubleshooting

### "Not authenticated" error
- Make sure you're logged in
- API requires Flask-Login session

### "Address not found" error
- Check the address ID exists
- Users can only access their own addresses

### Validation errors
- Check all required fields are provided
- Verify minimum length requirements
- Use `/api/addresses/validate` to test

### Network errors
- Ensure server is running on port 8000
- Check browser console for errors
- Verify CORS if using external domain

## 🎓 Learning Resources

1. **Interactive Test Console**: `http://localhost:8000/api-test`
2. **Complete Documentation**: `API_DOCUMENTATION.md`
3. **Live Example**: Checkout page at `http://localhost:8000/checkout`
4. **Code Examples**: Check `templates/checkout.html` for AJAX implementation

## 🚀 Next Steps

1. ✅ Test the API using the test console
2. ✅ Try adding an address from the checkout page
3. ✅ Read the full API documentation
4. ✅ Integrate the API into your custom pages
5. ✅ Implement address management in user profile

---

**Happy Coding! 🎉**

For issues or questions, check the server logs or API documentation.

