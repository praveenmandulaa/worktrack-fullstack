
import argon2 from "argon2";
import jwt from "jsonwebtoken";

import { pool } from "../config/database";
import { env } from "../config/env";
import { AppError } from "../utils/app-error";

export class AuthService {

    async register(
        name: string,
        email: string,
        password: string
    ) {

        const passwordHash =
            await argon2.hash(password);

        const result = await pool.query(
            `
            INSERT INTO users (
                name, email, password_hash,
                role, is_active
            )
            VALUES ($1, $2, $3, 'employee', TRUE)
            RETURNING
                id, name, email,
                role, is_active, created_at
            `,
            [
                name,
                email.toLowerCase(),
                passwordHash
            ]
        );

        return result.rows[0];
    }

    async login(email: string, password: string) {

        const result = await pool.query(
            `
            SELECT *
            FROM users
            WHERE email = $1
            `,
            [email.toLowerCase()]
        );

        const user = result.rows[0];

        if (
            !user ||
            !(await argon2.verify(
                user.password_hash,
                password
            ))
        ) {
            throw new AppError(
                401, "Invalid email or password"
            );
        }

        if (!user.is_active) {
            throw new AppError(
                403, "Inactive user"
            );
        }

        const token = jwt.sign(
            {},
            env.JWT_SECRET_KEY,
            {
                algorithm: "HS256",
                subject: String(user.id),
                expiresIn:
                    env.JWT_EXPIRES_IN_MINUTES * 60
            }
        );

        return {
            access_token: token,
            token_type: "bearer"
        };
    }
}
