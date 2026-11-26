
import app from "./app";
import { env } from "./config/env";
import { pool } from "./config/database";

const server = app.listen(env.PORT, () => {
    console.log(
        `WorkTrack API running at http://localhost:${env.PORT}`
    );
});

function shutdown() {
    server.close(async () => {
        await pool.end();
        process.exit(0);
    });
}

process.on("SIGINT", shutdown);
process.on("SIGTERM", shutdown);
