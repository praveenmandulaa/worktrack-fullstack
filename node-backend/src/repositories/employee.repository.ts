
import { pool } from "../config/database";

import {
    Employee,
    EmployeeInput,
    EmployeeFilters
} from "../types/employee.types";

export class EmployeeRepository {

    async findById(id: number) {
        const result = await pool.query<Employee>(
            "SELECT * FROM employees WHERE id = $1",
            [id]
        );

        return result.rows[0] ?? null;
    }

    async findByEmail(email: string) {
        const result = await pool.query(
        "SELECT * FROM employees WHERE email = $1",
        [email]
    );

        return result.rows[0] ?? null;
    }

    async findAll(filters: EmployeeFilters) {

        const conditions: string[] = [];
        const values: unknown[] = [];

        if (filters.search) {
            values.push(`%${filters.search}%`);

            const position = values.length;

            conditions.push(`
                (
                    name ILIKE $${position}
                    OR email ILIKE $${position}
                    OR designation ILIKE $${position}
                )
            `);
        }

        if (filters.department) {
            values.push(filters.department);

            conditions.push(
                `department = $${values.length}`
            );
        }

        const where = conditions.length
            ? `WHERE ${conditions.join(" AND ")}`
            : "";

        const countResult = await pool.query(
            `SELECT COUNT(*) FROM employees ${where}`,
            values
        );

        const total = Number(countResult.rows[0].count);

        const allowedSort = [
            "id", "name", "salary", "created_at"
        ];

        const sort = allowedSort.includes(filters.sort)
            ? filters.sort
            : "id";

        const order = filters.order === "desc"
            ? "DESC"
            : "ASC";

        const offset =
            (filters.page - 1) * filters.limit;

        const result = await pool.query<Employee>(
            `
            SELECT *
            FROM employees
            ${where}
            ORDER BY ${sort} ${order}, id ASC
            LIMIT $${values.length + 1}
            OFFSET $${values.length + 2}
            `,
            [...values, filters.limit, offset]
        );

        return {
            total,
            page: filters.page,
            limit: filters.limit,
            total_pages: Math.ceil(total / filters.limit),
            items: result.rows
        };
    }

    async create(data: EmployeeInput) {

        const result = await pool.query<Employee>(
            `
            INSERT INTO employees (
                name, email, department,
                designation, salary, is_active
            )
            VALUES ($1, $2, $3, $4, $5, $6)
            RETURNING *
            `,
            [
                data.name,
                data.email,
                data.department,
                data.designation,
                data.salary,
                data.is_active
            ]
        );

        return result.rows[0];
    }

    async update(id: number, data: EmployeeInput) {

        const result = await pool.query<Employee>(
            `
            UPDATE employees
            SET
                name = $1,
                email = $2,
                department = $3,
                designation = $4,
                salary = $5,
                is_active = $6,
                updated_at = NOW()
            WHERE id = $7
            RETURNING *
            `,
            [
                data.name,
                data.email,
                data.department,
                data.designation,
                data.salary,
                data.is_active,
                id
            ]
        );

        return result.rows[0] ?? null;
    }

    async delete(id: number) {

        const result = await pool.query(
            "DELETE FROM employees WHERE id = $1",
            [id]
        );

        return (result.rowCount ?? 0) > 0;
    }

    async getStatistics() {

        const result = await pool.query(`
            SELECT
                COUNT(*)::int AS total_employees,

                COUNT(*) FILTER (
                    WHERE is_active = TRUE
                )::int AS active_employees,

                AVG(salary) AS average_salary,

                MAX(salary) AS max_salary,

                MIN(salary) AS min_salary

            FROM employees
        `);

        return result.rows[0];
    }
}
