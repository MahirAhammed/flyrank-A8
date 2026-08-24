# PDF Generator

## Stage 5: Duplicate Requests
> T ensure idempotency, this check protects against multiple requests for "Generate report", or a client retrying a slow request, from silently piling up duplicate files and rows. A real-world example: an e-commerce checkout that emails an order confirmation on every POST, without an idempotency check.