# SecureVault API Reference

**Document ID:** PRD-SV-055
**Last Updated:** 2024-03-01
**Owner:** SecureVault Product Team
**Classification:** Public

---

## Overview

The SecureVault API allows you to programmatically manage secrets, authentication, and policies. All API endpoints use JSON for request and response bodies.

---

## Base URL

```
https://api.securevault.novatech.com/v1
```

---

## Authentication

### Token Authentication

Include your token in the `Authorization` header:

```bash
curl -H "Authorization: Bearer $VAULT_TOKEN" \
  https://api.securevault.novatech.com/v1/secret/data/myapp
```

### AppRole Authentication

```bash
# Step 1: Get token from AppRole
curl -X POST https://api.securevault.novatech.com/v1/auth/approle/login \
  -d '{"role_id": "abc123", "secret_id": "xyz789"}'

# Response:
{
  "auth": {
    "client_token": "hvs.TOKEN...",
    "lease_duration": 3600,
    "renewable": true
  }
}

# Step 2: Use token for subsequent requests
curl -H "Authorization: Bearer hvs.TOKEN..." \
  https://api.securevault.novatech.com/v1/secret/data/myapp
```

---

## Secrets

### Read Secret

```http
GET /v1/secret/data/{path}
```

**Request:**
```bash
curl -H "Authorization: Bearer $TOKEN" \
  https://api.securevault.novatech.com/v1/secret/data/myapp/config
```

**Response:**
```json
{
  "request_id": "abc123",
  "data": {
    "data": {
      "username": "admin",
      "password": "secret123"
    },
    "metadata": {
      "created_time": "2024-07-25T10:00:00Z",
      "version": 3
    }
  }
}
```

### Create/Update Secret

```http
POST /v1/secret/data/{path}
```

**Request:**
```bash
curl -X POST -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"data": {"username": "admin", "password": "newpass"}}' \
  https://api.securevault.novatech.com/v1/secret/data/myapp/config
```

**Response:**
```json
{
  "request_id": "def456",
  "data": {
    "created_time": "2024-07-25T10:05:00Z",
    "version": 4
  }
}
```

### Patch Secret

```http
PATCH /v1/secret/data/{path}
```

**Request:**
```bash
curl -X PATCH -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/merge-patch+json" \
  -d '{"data": {"password": "updated"}}' \
  https://api.securevault.novatech.com/v1/secret/data/myapp/config
```

### Delete Secret

```http
DELETE /v1/secret/data/{path}
```

Soft delete (recoverable):
```bash
curl -X DELETE -H "Authorization: Bearer $TOKEN" \
  https://api.securevault.novatech.com/v1/secret/data/myapp/config
```

Permanent delete:
```bash
curl -X DELETE -H "Authorization: Bearer $TOKEN" \
  https://api.securevault.novatech.com/v1/secret/metadata/myapp/config
```

### List Secrets

```http
LIST /v1/secret/metadata/{path}
```

**Request:**
```bash
curl -X LIST -H "Authorization: Bearer $TOKEN" \
  https://api.securevault.novatech.com/v1/secret/metadata/myapp
```

**Response:**
```json
{
  "request_id": "ghi789",
  "data": {
    "keys": ["config", "database", "api-keys"]
  }
}
```

### Read Secret Version

```http
GET /v1/secret/data/{path}?version={n}
```

```bash
curl -H "Authorization: Bearer $TOKEN" \
  "https://api.securevault.novatech.com/v1/secret/data/myapp/config?version=2"
```

### Undelete Secret

```http
POST /v1/secret/undelete/{path}
```

```bash
curl -X POST -H "Authorization: Bearer $TOKEN" \
  -d '{"versions": [3, 4]}' \
  https://api.securevault.novatech.com/v1/secret/undelete/myapp/config
```

---

## Dynamic Secrets

### Database Credentials

```http
GET /v1/database/creds/{role}
```

**Request:**
```bash
curl -H "Authorization: Bearer $TOKEN" \
  https://api.securevault.novatech.com/v1/database/creds/myapp-role
```

**Response:**
```json
{
  "request_id": "jkl012",
  "lease_id": "database/creds/myapp-role/abc123",
  "lease_duration": 3600,
  "renewable": true,
  "data": {
    "username": "v-approle-myapp-abc123",
    "password": "A1b2C3d4E5f6G7h8"
  }
}
```

### AWS Credentials

```http
GET /v1/aws/creds/{role}
```

**Response:**
```json
{
  "lease_id": "aws/creds/developer-role/xyz789",
  "lease_duration": 3600,
  "data": {
    "access_key": "AKIAIOSFODNN7EXAMPLE",
    "secret_key": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
    "security_token": null
  }
}
```

---

## Leases

### Renew Lease

```http
POST /v1/sys/leases/renew
```

```bash
curl -X POST -H "Authorization: Bearer $TOKEN" \
  -d '{"lease_id": "database/creds/myapp-role/abc123"}' \
  https://api.securevault.novatech.com/v1/sys/leases/renew
```

### Revoke Lease

```http
POST /v1/sys/leases/revoke
```

```bash
curl -X POST -H "Authorization: Bearer $TOKEN" \
  -d '{"lease_id": "database/creds/myapp-role/abc123"}' \
  https://api.securevault.novatech.com/v1/sys/leases/revoke
```

---

## Transit (Encryption)

### Encrypt

```http
POST /v1/transit/encrypt/{key}
```

**Request:**
```bash
curl -X POST -H "Authorization: Bearer $TOKEN" \
  -d '{"plaintext": "c2VjcmV0IGRhdGE="}' \
  https://api.securevault.novatech.com/v1/transit/encrypt/my-key
```

**Response:**
```json
{
  "data": {
    "ciphertext": "vault:v1:8SDd3WHDOjf7mq69CyCqYjBXAiQQAVZ..."
  }
}
```

### Decrypt

```http
POST /v1/transit/decrypt/{key}
```

**Request:**
```bash
curl -X POST -H "Authorization: Bearer $TOKEN" \
  -d '{"ciphertext": "vault:v1:8SDd3WHDOjf7mq69CyCqYjBXAiQQAVZ..."}' \
  https://api.securevault.novatech.com/v1/transit/decrypt/my-key
```

**Response:**
```json
{
  "data": {
    "plaintext": "c2VjcmV0IGRhdGE="
  }
}
```

---

## PKI

### Issue Certificate

```http
POST /v1/pki/issue/{role}
```

**Request:**
```bash
curl -X POST -H "Authorization: Bearer $TOKEN" \
  -d '{
    "common_name": "api.example.com",
    "alt_names": "api2.example.com",
    "ttl": "720h"
  }' \
  https://api.securevault.novatech.com/v1/pki/issue/web-server
```

**Response:**
```json
{
  "data": {
    "certificate": "-----BEGIN CERTIFICATE-----...",
    "private_key": "-----BEGIN RSA PRIVATE KEY-----...",
    "ca_chain": ["-----BEGIN CERTIFICATE-----..."],
    "serial_number": "12:34:56:78:90:ab:cd:ef",
    "expiration": 1735689600
  }
}
```

### Revoke Certificate

```http
POST /v1/pki/revoke
```

```bash
curl -X POST -H "Authorization: Bearer $TOKEN" \
  -d '{"serial_number": "12:34:56:78:90:ab:cd:ef"}' \
  https://api.securevault.novatech.com/v1/pki/revoke
```

---

## Policies

### Read Policy

```http
GET /v1/sys/policies/acl/{name}
```

**Response:**
```json
{
  "data": {
    "name": "developer",
    "policy": "path \"secret/data/myapp/*\" {\n  capabilities = [\"read\", \"list\"]\n}"
  }
}
```

### Create/Update Policy

```http
POST /v1/sys/policies/acl/{name}
```

```bash
curl -X POST -H "Authorization: Bearer $TOKEN" \
  -d '{
    "policy": "path \"secret/data/myapp/*\" {\n  capabilities = [\"read\", \"list\"]\n}"
  }' \
  https://api.securevault.novatech.com/v1/sys/policies/acl/developer
```

### List Policies

```http
LIST /v1/sys/policies/acl
```

### Delete Policy

```http
DELETE /v1/sys/policies/acl/{name}
```

---

## Token Management

### Lookup Token

```http
POST /v1/auth/token/lookup-self
```

**Response:**
```json
{
  "data": {
    "accessor": "abc123",
    "creation_time": 1721908800,
    "creation_ttl": 2764800,
    "display_name": "user-jane@novatech.com",
    "expire_time": "2024-08-25T10:00:00Z",
    "policies": ["default", "developer"]
  }
}
```

### Renew Token

```http
POST /v1/auth/token/renew-self
```

### Revoke Token

```http
POST /v1/auth/token/revoke-self
```

---

## Audit

### List Audit Events

```http
GET /v1/sys/audit-hash/{path}
```

---

## Error Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 204 | Success (no content) |
| 400 | Bad request |
| 403 | Permission denied |
| 404 | Not found |
| 429 | Rate limited |
| 500 | Internal error |
| 503 | Service unavailable |

### Error Response Format

```json
{
  "errors": [
    "permission denied"
  ]
}
```

---

## Rate Limits

| Endpoint Type | Limit |
|---------------|-------|
| Read operations | 1000/minute |
| Write operations | 100/minute |
| Authentication | 50/minute |
| List operations | 500/minute |

Rate limit headers:
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 950
X-RateLimit-Reset: 1721909000
```

---

## SDKs

Official SDKs available:

| Language | Package |
|----------|---------|
| JavaScript | `@novatech/securevault` |
| Python | `novatech-securevault` |
| Go | `github.com/novatech/securevault-go` |
| Java | `com.novatech:securevault-java` |
| Ruby | `novatech-securevault` |

### JavaScript Example

```javascript
const SecureVault = require('@novatech/securevault');

const client = new SecureVault({
  address: 'https://api.securevault.novatech.com',
  token: process.env.VAULT_TOKEN
});

const secret = await client.read('secret/data/myapp/config');
console.log(secret.data.data.password);
```

### Python Example

```python
import securevault

client = securevault.Client(
    url='https://api.securevault.novatech.com',
    token=os.environ['VAULT_TOKEN']
)

secret = client.secrets.kv.v2.read_secret_version(
    path='myapp/config'
)
print(secret['data']['data']['password'])
```

---

*Related Documents: CLI Reference (PRD-SV-050), Getting Started (PRD-SV-001), SDKs (PRD-SV-060)*
