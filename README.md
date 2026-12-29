# Symphonic API
HTTP server built with `fastapi`, `postgres`, and `docker`. Meant for integration with its frontend component, https://github.com/ItsMeSoham6508/Symphonic-web-client.

# Installation (Beta)
Installation, at this time (read more here: [Dev Note](https://github.com/ItsMeSoham6508/Symphonic-web-client/blob/main/src/lib/developers_note.md)), involves cloning this repo and running the following commands:

```cli
git clone https://github.com/ItsMeSoham6508/Symphonic-api.git
```

This application requires [docker](https://docs.docker.com/desktop/). Docker desktop is a clean and easy install.

Open the cloned repo in terminal. Build the symphonic docker image.
```cli
docker build -t symphonic .
```

Open `docker-compose.yml` in an editor of your choosing. Uncomment the commented lines.
```cli
docker compose up
```

Now the server and postgres client are up. Provided the defaults, your Symphonic API should be accessible at `http://localhost:8000`

# Trouble Shooting
Read dev note: [Dev Note](https://github.com/ItsMeSoham6508/Symphonic-web-client/blob/main/src/lib/developers_note.md)