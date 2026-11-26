
import { Pool } from "pg";
import { env } from "./env";

export const pool = new Pool({
    host: env.DB_HOST,
    port: env.DB_PORT,
    database: env.DB_NAME,
    user: env.DB_USER,
    password: env.DB_PASSWORD,

    max: 10,
    idleTimeoutMillis: 30000,
    connectionTimeoutMillis: 5000
});

pool.on("error", (error) => {
    console.error("Unexpected database error:", error);
});

export async function checkDatabase() {
    const result = await pool.query(
        "SELECT current_database() AS database"
    );

    return result.rows[0];
}
