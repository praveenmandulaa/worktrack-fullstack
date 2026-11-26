
import {
    Request,
    Response,
    NextFunction
} from "express";

import { ZodError } from "zod";
import { AppError } from "../utils/app-error";

export function errorHandler(
    error: unknown,
    req: Request,
    res: Response,
    next: NextFunction
): void {

    if (res.headersSent) {
        next(error);
        return;
    }

    if (error instanceof ZodError) {

        res.status(422).json({
            detail: error.issues
        });

        return;
    }

    if (error instanceof AppError) {

        res.status(error.statusCode).json({
            detail: error.message
        });

        return;
    }

    if (
        typeof error === "object" &&
        error !== null &&
        "code" in error
    ) {

        if (error.code === "23505") {

            res.status(409).json({
                detail: "Duplicate record"
            });

            return;
        }

        if (error.code === "23503") {

            res.status(409).json({
                detail: "Record is referenced by another record"
            });

            return;
        }
    }

    if (
        error instanceof SyntaxError &&
        "status" in error &&
        error.status === 400
    ) {
        res.status(400).json({
            detail: "Invalid JSON request"
        });

        return;
    }

    console.error(error);

    res.status(500).json({
        detail: "Internal server error"
    });
}
