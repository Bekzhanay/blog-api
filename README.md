# blog-api
Django Homework 1.
## ERD
![Blog API ERD](docs/erd.png)

## Homework 2 — Seeding and admin

### Seeding

```powershell
python manage.py seed
```

| Argument | Default | Description |
| --- | --- | --- |
| `--users` | `20` | Number of users to create |
| `--posts` | `100` | Number of posts to create |
| `--comments` | `500` | Number of comments to create |
| `--clear` | Off | Delete existing blog data and non-superusers before seeding |

Example:

```powershell
python manage.py seed --users 50 --posts 300 --comments 1500
```

### Admin screenshots

![Dashboard](docs/screenshots/dashboard.png)
![Post list with filters](docs/screenshots/post-list.png)
![Post edit page](docs/screenshots/post-edit.png)
![User list](docs/screenshots/user-list.png)

## Homework 3 — Django ORM

The seed command spreads post dates over the last 365 days.
About 30% of posts are edited 1–30 days after creation.
Comment dates are between their post's creation date and now.

### Queries

Run all read queries:

```powershell
python manage.py queries
```

Run one query:

```powershell
python manage.py queries --number 31
```

Show the executed SQL:

```powershell
python manage.py queries --number 6 --sql
```

Queries 40–44 change data and run only when selected with `--number`.

Example output:

```text
#6 has_drafts — 1 SQL query
  True
```

### Run on an empty database

```powershell
python manage.py migrate
python manage.py seed
python manage.py queries
python manage.py queries --number 41
```

## Homework 4 — REST API, JWT, Redis and Celery

### API endpoints

All endpoints use URLs without a trailing slash.

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/auths/v1/users/register | Register a user |
| POST | /api/auths/v1/users/login | Log in |
| POST | /api/auths/v1/token/refresh | Refresh the access token |
| GET | /api/auths/v1/users/me | Get the current user |
| PATCH | /api/auths/v1/users/me | Update the current user's name |
| GET | /api/blog/v1/categories | List categories |
| GET | /api/blog/v1/tags | List tags |
| GET | /api/blog/v1/posts | List published posts |
| POST | /api/blog/v1/posts | Create a post |
| GET | /api/blog/v1/posts/<id> | Get a post |
| PATCH | /api/blog/v1/posts/<id> | Update a post |
| DELETE | /api/blog/v1/posts/<id> | Delete a post |
| GET | /api/blog/v1/posts/<id>/comments | List comments |
| POST | /api/blog/v1/posts/<id>/comments | Create a comment |

The post list supports pagination with 10 posts per page and filtering
by category slug:

```text
/api/blog/v1/posts?page=2
/api/blog/v1/posts?category=django
```

Only the author can view their draft or update their post.
The author or a staff user can delete a published post.
Comments are available only for published posts.

### JWT authentication

Login returns the user profile in the response body and tokens
in the response headers:

- `X-Access-Token`: access token, valid for 15 minutes.
- `X-Refresh-Token`: refresh token, valid for one day.

For authenticated requests, send:

```text
Authorization: Bearer <access_token>
```

To refresh the access token, send a POST request to
`/api/auths/v1/token/refresh`:

```json
{
  "refresh": "<refresh_token>"
}
```

The new access token is returned in the `X-Access-Token` header.

### Local setup

Install the development requirements:

```powershell
python -m pip install -r requirements/dev.txt
```

Use the local environment with these configuration values:

```text
BLOG_ENV_ID=local
BLOG_REDIS_URL=redis://localhost:6379/0
```

Create and start Redis:

```powershell
docker run -d --name blog-redis -p 6379:6379 redis:7
```

If the container already exists, start it instead:

```powershell
docker start blog-redis
```

Check Redis:

```powershell
docker exec blog-redis redis-cli ping
```

Expected response: `PONG`.

Prepare the database and start Django:

```powershell
python manage.py migrate
python manage.py seed
python manage.py runserver
```

In another terminal with the virtual environment activated,
start the Celery worker on Windows:

```powershell
celery -A settings worker --loglevel=info --pool=solo
```

On Linux or macOS:

```bash
celery -A settings worker --loglevel=info
```

Categories and tags are cached in Redis for 600 seconds.

Creating a comment queues an email notification for the post author.
The local environment prints emails in the worker terminal.
Comments written by the post author do not send a notification.

### Postman

Import [the collection](docs/blog-api.postman_collection.json).

Set `base_url` to `http://127.0.0.1:8000`.
After login, copy the response tokens into the `access_token`
and `refresh_token` collection variables.
Set `post_id` to the ID returned when creating a post.