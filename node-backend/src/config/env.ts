
import dotenv from "dotenv";
import { z } from "zod";

dotenv.config();

const envSchema = z.object({
    PORT: z.coerce.number().int().positive().default(3000),

    NODE_ENV: z.enum([
        "development",
        "production",
        "test"
    ]).default("development"),

    DB_HOST: z.string().default("localhost"),
    DB_PORT: z.coerce.number().int().positive().default(5432),

    DB_NAME: z.string().min(1),
    DB_USER: z.string().min(1),
    DB_PASSWORD: z.string().min(1),

    JWT_SECRET_KEY: z.string().min(32),

    JWT_EXPIRES_IN_MINUTES:
        z.coerce.number().int().positive().default(30),

    FRONTEND_URL:
        z.string().default("http://localhost:5173")
});

export const env = envSchema.parse(process.env);
