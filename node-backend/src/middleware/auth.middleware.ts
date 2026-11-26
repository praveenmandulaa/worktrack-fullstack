
import {
    Request,
    Response,
    NextFunction
} from "express";

import jwt from "jsonwebtoken";

import { pool } from "../config/database";
import { env } from "../config/env";
import { AppError } from "../utils/app-error";

type Role = "admin" | "manager" | "employee";

interface AuthUser {
    id: number;
    name: string;
    email: string;
    role: Role;
    is_active: boolean;
    created_at: Date;
}

declare global {
    namespace Express {
        interface Request {
            user?: AuthUser;
        }
    }
}

export async function authenticate(
    req: Request,
    res: Response,
    next: NextFunction
) {

    const header = req.headers.authorization;

    if (!header || !header.startsWith("Bearer ")) {

        res.setHeader("WWW-Authenticate", "Bearer");

        throw new AppError(
            401, "Authentication required"
        );
    }

    const token = header.slice(7);

    let payload: string | jwt.JwtPayload;

    try {

        payload = jwt.verify(
            token,
            env.JWT_SECRET_KEY,
            {
                algorithms: ["HS256"]
            }
        );

    } catch {

        res.setHeader("WWW-Authenticate", "Bearer");

        throw new AppError(
            401, "Invalid or expired token"
        );
    }

    if (
        typeof payload === "string" ||
        typeof payload.sub !== "string" ||
        typeof payload.exp !== "number" ||
        typeof payload.iat !== "number"
    ) {
        throw new AppError(
            401, "Invalid token payload"
        );
    }

    const userId = Number(payload.sub);

    if (
        !Number.isSafeInteger(userId) ||
        userId <= 0
    ) {
        throw new AppError(
            401, "Invalid user identity"
        );
    }

    const result = await pool.query<AuthUser>(
        `
        SELECT
            id, name, email,
            role, is_active, created_at
        FROM users
        WHERE id = $1
        `,
        [userId]
    );

    const user = result.rows[0];

    if (!user) {
        throw new AppError(
            401, "User not found"
        );
    }

    if (!user.is_active) {
        throw new AppError(
            403, "Inactive user"
        );
    }

    req.user = user;

    next();
}

export function authorize(...roles: Role[]) {

    return (
        req: Request,
        res: Response,
        next: NextFunction
    ) => {

        if (!req.user) {
            throw new AppError(
                401, "Authentication required"
            );
        }

        if (!roles.includes(req.user.role)) {

            throw new AppError(
                403, "Insufficient permissions"
            );
        }

        next();
    };
}
