
import { z } from "zod";

export const loginSchema = z.object({
    username: z.string().email(),
    password: z.string().min(1).max(128)
});

export const registerSchema = z.object({
    name: z.string().trim().min(2).max(100),
    email: z.string().trim().email().max(255),
    password: z.string().min(8).max(128)
});
