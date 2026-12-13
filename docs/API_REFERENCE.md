# Local HTTP interface

Run brain serve and open http://127.0.0.1:8000/docs for parameter schemas. Use GET /health. All other paths below start with /api/v1.

| Method | Routes |
| --- | --- |
| GET | /brain/status, /brain/capabilities, /knowledge/search, /knowledge/notes/{id}, /memory/search |
| GET | /graph, /graph/neighbors/{id}, /agents, /models, /workflows, /tasks/{id}, /learning/proposals |
| POST | /knowledge/notes, /knowledge/reindex, /memory/record, /models/recommend, /plans, /feedback |
| POST | /learning/proposals/{id}/approve, /learning/proposals/{id}/reject, /learning/proposals/{id}/rollback |

```powershell
$base = 'http://127.0.0.1:8000/api/v1'
Invoke-RestMethod "$base/knowledge/search?q=lighting"
$payload = @{brief='Plan a 40-second Roblox horror short'} | ConvertTo-Json
Invoke-RestMethod "$base/plans" -Method Post -ContentType application/json -Body $payload
```

Use project.id to look up tasks. Capture fields include title, body, type, domain, optional project and consent. Review actions are explicit operator decisions. Invalid schemas return 422, forbidden writes 403, conflicts 409 and unknown IDs 404. Incoming POST requests must have bounded Content-Length. The OpenAPI JSON is available locally. Swagger UI may require browser access to its CDN.
