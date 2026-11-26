
import { z } from "zod";

export const employeeSchema = z.object({
    name: z.string().trim().min(2).max(100),

    email: z.string().trim().email().max(255),

    department: z.string().trim().min(2).max(100),

    designation: z.string().trim().min(2).max(100),

    salary: z.number()
        .positive()
        .max(9999999999.99)
        .refine(
            value =>
                Math.abs(
                    value * 100 - Math.round(value * 100)
                ) < 0.001,
            "Salary must have at most two decimal places"
        ),

    is_active: z.boolean().default(true)
});

export const employeeIdSchema =
    z.coerce.number().int().positive();

export const employeeFilterSchema = z.object({
    page: z.coerce.number().int().min(1).default(1),

    limit: z.coerce.number().int().min(1).max(100).default(10),

    search: z.string().optional(),

    department: z.string().optional(),

    sort: z.enum([
        "id",
        "name",
        "salary",
        "created_at"
    ]).default("id"),

    order: z.enum(["asc", "desc"]).default("asc")
});
