```mermaid
graph LR
 A[Requirements] --> B[SQLite and Flask]
 B --> C[Authentication]
 C --> D[CSR and application]
 D --> E[Admin review]
 E --> F[CRT PDF QR]
 F --> G[QA and release]
 C --> H[Tariffs]
 H --> D
```
