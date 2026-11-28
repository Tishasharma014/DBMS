# FoodLoop ER Diagram

```mermaid
erDiagram
 USERS ||--o| ORGANIZATIONS : owns
 USERS ||--o{ DONATIONS : creates
 FOOD_CATEGORIES ||--o{ DONATIONS : classifies
 DONATIONS ||--o{ DONATION_REQUESTS : receives
 USERS ||--o{ DONATION_REQUESTS : submits
 DONATION_REQUESTS ||--o| COLLECTIONS : results_in
 DONATIONS ||--o| FOOD_SAFETY_RECORDS : has
 USERS ||--o{ NOTIFICATIONS : receives
 USERS ||--o{ AUDIT_LOGS : generates
```

## Normalization notes
- 1NF: attributes hold atomic values; repeating groups are separated into child tables.
- 2NF: each non-key attribute depends on the whole primary key. Tables use single-column surrogate primary keys.
- 3NF: category descriptions, organization details, user details, and request/collection details are stored separately to reduce transitive dependencies.
