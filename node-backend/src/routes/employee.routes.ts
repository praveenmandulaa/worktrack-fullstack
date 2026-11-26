
import { Router } from "express";

import {
    getEmployees,
    getEmployee,
    createEmployee,
    updateEmployee,
    deleteEmployee,
    getStatistics
} from "../controllers/employee.controller";

import {
    authenticate,
    authorize
} from "../middleware/auth.middleware";

const router = Router();

router.use(authenticate);

router.get(
    "/",
    authorize("admin", "manager"),
    getEmployees
);

router.get(
    "/stats",
    authorize("admin", "manager"),
    getStatistics
);

router.get(
    "/:id",
    authorize("admin", "manager"),
    getEmployee
);

router.post(
    "/",
    authorize("admin", "manager"),
    createEmployee
);

router.put(
    "/:id",
    authorize("admin", "manager"),
    updateEmployee
);

router.delete(
    "/:id",
    authorize("admin"),
    deleteEmployee
);

export default router;
