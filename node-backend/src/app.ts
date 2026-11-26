
import express from "express";
import cors from "cors";
import helmet from "helmet";

import { env } from "./config/env";
import { checkDatabase } from "./config/database";

import employeeRoutes from "./routes/employee.routes";
import authRoutes from "./routes/auth.routes";

import { errorHandler }
    from "./middleware/error.middleware";

const app = express();

app.use(helmet());

app.use(cors({
    origin: env.FRONTEND_URL
}));

app.use(express.json({ limit: "1mb" }));
app.use(express.urlencoded({ extended: false }));

app.get("/", (req, res) => {

    res.json({
        message: "WorkTrack Node.js API",
        version: "1.0.0"
    });
});

app.get("/health", (req, res) => {

    res.json({
        status: "healthy",
        framework: "Express",
        environment: env.NODE_ENV
    });
});

app.get("/health/database", async (req, res) => {

    try {

        const result = await checkDatabase();

        res.json({
            status: "healthy",
            database: result.database
        });

    } catch (error) {

        console.error(error);

        res.status(503).json({
            detail: "Database connection failed"
        });
    }
});

app.use("/auth", authRoutes);

app.use("/employees", employeeRoutes);

app.use((req, res) => {

    res.status(404).json({
        detail: "Endpoint not found"
    });
});

app.use(errorHandler);

export default app;
