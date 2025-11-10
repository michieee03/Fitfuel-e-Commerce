# FitFuel Address API Documentation

## Overview
RESTful API endpoints for managing user shipping addresses in the FitFuel application.

**Base URL:** `http://localhost:8000`

**Authentication:** All endpoints require user authentication via Flask-Login session.

---

## Endpoints

### 1. Get All Addresses

**GET** `/api/addresses`

Retrieve all shipping addresses for the authenticated user.

**Response (200 OK):**
```json
{
  "success": true,
  "count": 2,
  "addresses": [
    {
      "address_id": 1,
      "full_name": "John Doe",
      "phone": "09123456789",
      "address_line1": "123 Main Street",
      "address_line2": "Unit 4B",
      "city": "Manila",
      "province": "Metro Manila",
      "postal_code": "1000",
      "country": "Philippines",
      "is_default": true,
      "created_at": "2025-01-15T10:30:00"
    },
    {
      "address_id": 2,
      "full_name": "John Doe",
      "phone": "09123456789",
      "address_line1": "456 Oak Avenue",
      "address_line2": "",
      "city": "Quezon City",
      "province": "Metro Manila",
      "postal_code": "1100",
      "country": "Philippines",
      "is_default": false,
      "created_at": "2025-01-20T14:00:00"
    }
  ]
}
```

**Example JavaScript:**
```javascript
fetch('/api/addresses')
  .then(response => response.json())
  .then(data => {
    console.log('All addresses:', data.addresses);
  });
```

---

### 2. Get Specific Address

**GET** `/api/addresses/<address_id>`

Retrieve a specific address by ID.

**Parameters:**
- `address_id` (integer, path) - The ID of the address to retrieve

**Response (200 OK):**
```json
{
  "success": true,
  "address": {
    "address_id": 1,
    "full_name": "John Doe",
    "phone": "09123456789",
    "address_line1": "123 Main Street",
    "address_line2": "Unit 4B",
    "city": "Manila",
    "province": "Metro Manila",
    "postal_code": "1000",
    "country": "Philippines",
    "is_default": true,
    "created_at": "2025-01-15T10:30:00"
  }
}
```

**Error Response (404 Not Found):**
```json
{
  "success": false,
  "message": "Address not found"
}
```

**Example JavaScript:**
```javascript
fetch('/api/addresses/1')
  .then(response => response.json())
  .then(data => {
    if (data.success) {
      console.log('Address:', data.address);
    }
  });
```

---

### 3. Create New Address

**POST** `/api/addresses`

Create a new shipping address for the authenticated user.

**Request Body (JSON):**
```json
{
  "full_name": "John Doe",
  "phone": "09123456789",
  "address_line1": "123 Main Street",
  "address_line2": "Unit 4B",
  "city": "Manila",
  "province": "Metro Manila",
  "postal_code": "1000",
  "country": "Philippines",
  "is_default": false
}
```

**Required Fields:**
- `full_name` (string, min 2 characters)
- `phone` (string, min 10 characters)
- `address_line1` (string, min 5 characters)
- `city` (string)
- `province` (string)
- `postal_code` (string, min 4 characters)
- `country` (string)

**Optional Fields:**
- `address_line2` (string)
- `is_default` (boolean) - Set as default address

**Response (201 Created):**
```json
{
  "success": true,
  "message": "Address created successfully",
  "address": {
    "address_id": 3,
    "full_name": "John Doe",
    "phone": "09123456789",
    "address_line1": "123 Main Street",
    "address_line2": "Unit 4B",
    "city": "Manila",
    "province": "Metro Manila",
    "postal_code": "1000",
    "country": "Philippines",
    "is_default": false
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "success": false,
  "message": "full_name is required"
}
```

**Example JavaScript:**
```javascript
const addressData = {
  full_name: "John Doe",
  phone: "09123456789",
  address_line1: "123 Main Street",
  address_line2: "Unit 4B",
  city: "Manila",
  province: "Metro Manila",
  postal_code: "1000",
  country: "Philippines",
  is_default: false
};

fetch('/api/addresses', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify(addressData)
})
  .then(response => response.json())
  .then(data => {
    if (data.success) {
      console.log('Address created:', data.address);
    }
  });
```

---

### 4. Update Address

**PUT** `/api/addresses/<address_id>`

Update an existing shipping address.

**Parameters:**
- `address_id` (integer, path) - The ID of the address to update

**Request Body (JSON):**
```json
{
  "full_name": "Jane Doe",
  "phone": "09987654321",
  "city": "Makati",
  "is_default": true
}
```

**Note:** Only include fields you want to update. All fields are optional.

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Address updated successfully",
  "address": {
    "address_id": 1,
    "full_name": "Jane Doe",
    "phone": "09987654321",
    "address_line1": "123 Main Street",
    "address_line2": "Unit 4B",
    "city": "Makati",
    "province": "Metro Manila",
    "postal_code": "1000",
    "country": "Philippines",
    "is_default": true
  }
}
```

**Error Response (404 Not Found):**
```json
{
  "success": false,
  "message": "Address not found"
}
```

**Example JavaScript:**
```javascript
const updates = {
  city: "Makati",
  is_default: true
};

fetch('/api/addresses/1', {
  method: 'PUT',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify(updates)
})
  .then(response => response.json())
  .then(data => {
    if (data.success) {
      console.log('Address updated:', data.address);
    }
  });
```

---

### 5. Delete Address

**DELETE** `/api/addresses/<address_id>`

Delete a shipping address.

**Parameters:**
- `address_id` (integer, path) - The ID of the address to delete

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Address deleted successfully"
}
```

**Error Response (404 Not Found):**
```json
{
  "success": false,
  "message": "Address not found"
}
```

**Note:** If the deleted address was the default, another address will be automatically set as default.

**Example JavaScript:**
```javascript
if (confirm('Are you sure you want to delete this address?')) {
  fetch('/api/addresses/1', {
    method: 'DELETE'
  })
    .then(response => response.json())
    .then(data => {
      if (data.success) {
        console.log('Address deleted');
      }
    });
}
```

---

### 6. Set Default Address

**POST** `/api/addresses/<address_id>/set-default`

Set a specific address as the default shipping address.

**Parameters:**
- `address_id` (integer, path) - The ID of the address to set as default

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Default address updated successfully",
  "address_id": 1
}
```

**Error Response (404 Not Found):**
```json
{
  "success": false,
  "message": "Address not found"
}
```

**Note:** Setting a new default automatically removes the default status from other addresses.

**Example JavaScript:**
```javascript
fetch('/api/addresses/2/set-default', {
  method: 'POST'
})
  .then(response => response.json())
  .then(data => {
    if (data.success) {
      console.log('Default address updated');
    }
  });
```

---

### 7. Validate Address

**POST** `/api/addresses/validate`

Validate address data before submission.

**Request Body (JSON):**
```json
{
  "full_name": "John Doe",
  "phone": "09123456789",
  "address_line1": "123 Main Street",
  "city": "Manila",
  "province": "Metro Manila",
  "postal_code": "1000",
  "country": "Philippines"
}
```

**Response (200 OK - Valid):**
```json
{
  "success": true,
  "valid": true,
  "message": "Address is valid"
}
```

**Response (400 Bad Request - Invalid):**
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

**Validation Rules:**
- `full_name`: min 2 characters
- `phone`: min 10 characters
- `address_line1`: min 5 characters
- `city`: required
- `province`: required
- `postal_code`: min 4 characters
- `country`: required

**Example JavaScript:**
```javascript
const addressData = {
  full_name: "J",  // Too short
  phone: "123",    // Too short
  address_line1: "123 Main Street",
  city: "Manila",
  province: "Metro Manila",
  postal_code: "1000",
  country: "Philippines"
};

fetch('/api/addresses/validate', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify(addressData)
})
  .then(response => response.json())
  .then(data => {
    if (!data.valid) {
      console.log('Validation errors:', data.errors);
    }
  });
```

---

## Complete Usage Example

Here's a complete example of using the Address API in a frontend application:

```javascript
// Address Manager Class
class AddressManager {
  constructor() {
    this.baseUrl = '/api/addresses';
  }

  // Get all addresses
  async getAll() {
    try {
      const response = await fetch(this.baseUrl);
      return await response.json();
    } catch (error) {
      console.error('Error fetching addresses:', error);
      return { success: false, message: error.message };
    }
  }

  // Get single address
  async get(addressId) {
    try {
      const response = await fetch(`${this.baseUrl}/${addressId}`);
      return await response.json();
    } catch (error) {
      console.error('Error fetching address:', error);
      return { success: false, message: error.message };
    }
  }

  // Create new address
  async create(addressData) {
    try {
      const response = await fetch(this.baseUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(addressData)
      });
      return await response.json();
    } catch (error) {
      console.error('Error creating address:', error);
      return { success: false, message: error.message };
    }
  }

  // Update address
  async update(addressId, updates) {
    try {
      const response = await fetch(`${this.baseUrl}/${addressId}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(updates)
      });
      return await response.json();
    } catch (error) {
      console.error('Error updating address:', error);
      return { success: false, message: error.message };
    }
  }

  // Delete address
  async delete(addressId) {
    try {
      const response = await fetch(`${this.baseUrl}/${addressId}`, {
        method: 'DELETE'
      });
      return await response.json();
    } catch (error) {
      console.error('Error deleting address:', error);
      return { success: false, message: error.message };
    }
  }

  // Set default address
  async setDefault(addressId) {
    try {
      const response = await fetch(`${this.baseUrl}/${addressId}/set-default`, {
        method: 'POST'
      });
      return await response.json();
    } catch (error) {
      console.error('Error setting default:', error);
      return { success: false, message: error.message };
    }
  }

  // Validate address
  async validate(addressData) {
    try {
      const response = await fetch(`${this.baseUrl}/validate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(addressData)
      });
      return await response.json();
    } catch (error) {
      console.error('Error validating address:', error);
      return { success: false, message: error.message };
    }
  }
}

// Usage
const addressManager = new AddressManager();

// Get all addresses
const allAddresses = await addressManager.getAll();
console.log('My addresses:', allAddresses);

// Create new address
const newAddress = await addressManager.create({
  full_name: "John Doe",
  phone: "09123456789",
  address_line1: "123 Main St",
  address_line2: "Unit 4B",
  city: "Manila",
  province: "Metro Manila",
  postal_code: "1000",
  country: "Philippines",
  is_default: true
});
console.log('Created:', newAddress);

// Update address
const updated = await addressManager.update(1, { city: "Makati" });
console.log('Updated:', updated);

// Set default
const defaultSet = await addressManager.setDefault(2);
console.log('Default set:', defaultSet);

// Delete address
const deleted = await addressManager.delete(3);
console.log('Deleted:', deleted);
```

---

## Error Handling

All endpoints return consistent error responses:

**Status Codes:**
- `200 OK` - Success
- `201 Created` - Resource created successfully
- `400 Bad Request` - Invalid request data
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

**Error Response Format:**
```json
{
  "success": false,
  "message": "Error description"
}
```

---

## Testing

You can test the API using:

1. **Browser Console (for GET requests):**
```javascript
fetch('/api/addresses').then(r => r.json()).then(console.log)
```

2. **curl:**
```bash
# Get all addresses
curl http://localhost:8000/api/addresses

# Create new address
curl -X POST http://localhost:8000/api/addresses \
  -H "Content-Type: application/json" \
  -d '{"full_name":"John Doe","phone":"09123456789","address_line1":"123 Main St","city":"Manila","province":"Metro Manila","postal_code":"1000","country":"Philippines"}'
```

3. **Postman or Insomnia:** Import these endpoints and test them interactively.

---

## Notes

- All endpoints require user authentication
- Addresses are user-specific (users can only access their own addresses)
- Setting a new default address automatically removes default status from other addresses
- If you delete the default address, another address is automatically set as default
- The first address created is automatically set as default

---

## Support

For issues or questions, check the application logs or contact the development team.

