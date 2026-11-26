
import { Request, Response } from "express";

import { AuthService }
    from "../services/auth.service";

import {
    loginSchema,
    registerSchema
} from "../schemas/auth.schema";

const service = new AuthService();

export async function register(
    req: Request, res: Response
) {

    const data = registerSchema.parse(req.body);

    const user = await service.register(
        data.name,
        data.email,
        data.password
    );

    res.status(201).json(user);
}

export async function login(
    req: Request, res: Response
) {

    const data = loginSchema.parse(req.body);

    const result = await service.login(
        data.username,
        data.password
    );

    res.json(result);
}

export function getCurrentUser(
    req: Request, res: Response
) {

    res.json(req.user);
}
