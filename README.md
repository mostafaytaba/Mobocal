# Mobocal

Mobocal (موبوکال) is a Persian, right-to-left phone specification and comparison
site. It collects real device data from [NanoReview](https://nanoreview.net),
stores it as a JSON catalog, and renders fast, SEO-friendly pages for individual
phones, side-by-side comparisons, benchmark rankings and chips.

## Highlights

- Full spec sheets (display, design, hardware, memory, software, battery, camera,
  network, sound, other) with a NanoReview-style structure.
- 0-100 category scores (display, camera, performance, gaming, battery,
  connectivity, overall) rendered as progress bars.
- Benchmark widgets: Geekbench 6 (single/multi/GPU), AnTuTu 11 (total, CPU, GPU,
  UX, memory), DxOMark (main camera and selfie), plus brightness, battery life and
  max loudness bars.
- Two-device comparison with a distinct color per phone, sticky legend and
  aligned progress bars.
- Rankings per benchmark, chip pages, search, sitemap, robots and JSON-LD.
- Persian UI with Latin digits, local Dastkhat font and a self-hosted brand logo.

## Stack

| Layer | Technology |
| --- | --- |
| API | FastAPI, Pydantic v2, SQLAlchemy 2 (async), asyncpg, Alembic |
| Data | PostgreSQL 16 (fixed tables plus JSONB specs), Redis cache |
| Background | Celery worker/beat (optional `workers` profile) |
| Web | Next.js 15 App Router, React 19, TypeScript, Tailwind CSS, ISR |
| Runtime | Docker Compose |

## Repository layout

```
mobokal/
├── apps/
│   ├── api/                     FastAPI service
│   │   ├── app/
│   │   │   ├── core/            config, logging, cache, seed scope
│   │   │   ├── db/              models, session, catalog JSON, seeders
│   │   │   ├── modules/         catalog, chips, benchmarks, compare, search, auth, admin
│   │   │   ├── scrapers/        scraper base, HTTP client, matching
│   │   │   └── workers/         Celery app and tasks
│   │   ├── alembic/             migrations
│   │   └── tests/
│   └── web/                     Next.js frontend
│       ├── public/brand/        logo assets
│       ├── public/phones/       self-hosted product photos
│       └── src/
│           ├── app/             routes (App Router)
│           ├── components/      UI components
│           └── lib/             API client, specs, benchmarks, types
├── docs/                        design and data documentation
├── scrape_tools/                NanoReview scraper and CSV -> JSON converter
└── docker-compose.yml
```

## Quick start

```bash
cp .env.example .env            # then set strong secrets
docker compose up -d --build
docker compose exec api alembic upgrade head
docker compose exec api python -m app.db.upsert_phones
```

- Web: http://localhost:3000
- API docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

The web container talks to the API over the internal `mobokal_net` network
(`API_URL=http://api:8000`). `NEXT_PUBLIC_SITE_URL` is used for canonical URLs,
the sitemap and Open Graph metadata.

## Configuration

All settings come from `.env` (see `.env.example`):

| Variable | Purpose |
| --- | --- |
| `POSTGRES_PASSWORD` | Password for the dedicated `mobocal` database user |
| `DATABASE_URL` | Async SQLAlchemy DSN |
| `REDIS_URL` | Redis connection for caching and Celery |
| `CACHE_TTL_SECONDS` | Compare/response cache TTL |
| `JWT_SECRET` | Signing key for admin tokens |
| `JWT_EXPIRE_MINUTES` | Admin token lifetime |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | Bootstrap admin credentials |
| `CORS_ORIGINS` | Comma-separated allowed origins |

## Data pipeline

Each phone is one JSON file in `apps/api/app/db/data/<slug>.json`. That catalog is
the single source of truth; `app/db/phones_catalog.py` loads every file and
`upsert_phones` writes them into the database idempotently (brands and chips are
created on demand).

To add a phone:

```bash
# 1. scrape NanoReview (runs inside the API image, which has curl_cffi)
docker compose run --rm --no-deps -v "$PWD/scrape_tools:/scrape" \
  --entrypoint bash api -lc \
  "pip install -q curl_cffi beautifulsoup4 lxml && \
   python /scrape/nanoreview_scraper.py https://nanoreview.net/en/phone/<slug> --out /scrape/out"

# 2. convert the CSV into a catalog JSON
docker compose run --rm --no-deps -v "$PWD/scrape_tools:/scrape" \
  --entrypoint python api /scrape/gen_entry.py /scrape/out/<slug>.csv /scrape/out/<slug>.json

# 3. copy the JSON into the catalog and the photo into the web app
cp scrape_tools/out/<slug>.json apps/api/app/db/data/
cp scrape_tools/out/images/<slug>.jpg apps/web/public/phones/

# 4. upsert into the database
docker compose exec api python -m app.db.upsert_phones
```

The scraper downloads each product photo from NanoReview into
`out/images/<slug>.jpg` and writes an internal `image_url` (`/phones/<slug>.jpg`)
into the CSV/JSON, so the site never depends on the external host. Use
`--skip-images` to skip photos. See `docs/adding-phones.md` for details.

## API (v1)

| Method | Path | Description |
| --- | --- | --- |
| GET | `/api/v1/products` | List with brand/category/RAM/battery/chip filters, cursor pagination |
| GET | `/api/v1/products/{slug}` | Device detail (accepts `brand-slug` and full slugs) |
| GET | `/api/v1/products/{slug}/benchmarks` | Benchmark results for a device |
| GET | `/api/v1/chips/{slug}` | Chip detail plus devices using it |
| GET | `/api/v1/compare?ids=1,2` | Compare up to 4 devices with per-row winners |
| GET | `/api/v1/rankings/{test_slug}` | Ranking for one benchmark |
| GET | `/api/v1/search?q=` | Fast search (pg_trgm) |
| POST | `/api/v1/auth/token` | Admin login (JWT) |
| POST | `/api/v1/admin/products` | Create device (admin) |
| PATCH | `/api/v1/admin/products/{id}` | Update device (admin) |
| POST | `/api/v1/admin/benchmarks/results` | Upsert benchmark result (admin) |
| POST | `/api/v1/admin/scrapers/{source}/run` | Queue a scraper run (admin) |

## Development

```bash
# API tests
docker run --rm -v "$PWD/apps/api:/app" -w /app mobokal/api:local python -m pytest -q

# Frontend (requires Node 22)
cd apps/web
npm install
API_URL=http://localhost:8000 NEXT_PUBLIC_SITE_URL=http://localhost:3000 npm run dev
```

Celery workers are disabled by default; enable them with
`docker compose --profile workers up -d`.

## Deployment

The production instance runs from `/opt/mobokal` with Docker Compose:

```bash
docker compose build api web
docker compose up -d --force-recreate --no-deps api web
```

## Data attribution

Specifications, scores and benchmark values are derived from NanoReview and
belong to their respective owners. Benchmark names (Geekbench, AnTuTu, DxOMark)
are trademarks of their owners. Product photos are self-hosted copies of the
NanoReview thumbnails for editorial use; replace them with licensed assets before
any commercial redistribution.
