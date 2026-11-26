
import { Request, Response } from "express";

import { EmployeeService }
    from "../services/employee.service";

import {
    employeeSchema,
    employeeIdSchema,
    employeeFilterSchema
} from "../schemas/employee.schema";

const service = new EmployeeService();

export async function getEmployees(
    req: Request, res: Response
) {

    const filters =
        employeeFilterSchema.parse(req.query);

    const result =
        await service.getEmployees(filters);

    res.json(result);
}

export async function getEmployee(
    req: Request, res: Response
) {

    const id =
        employeeIdSchema.parse(req.params.id);

    res.json(await service.getEmployee(id));
}

export async function createEmployee(
    req: Request, res: Response
) {

    const data = employeeSchema.parse(req.body);

    const employee =
        await service.createEmployee(data);

    res.status(201).json(employee);
}

export async function updateEmployee(
    req: Request, res: Response
) {

    const id =
        employeeIdSchema.parse(req.params.id);

    const data = employeeSchema.parse(req.body);

    res.json(
        await service.updateEmployee(id, data)
    );
}

export async function deleteEmployee(
    req: Request, res: Response
) {

    const id =
        employeeIdSchema.parse(req.params.id);

    await service.deleteEmployee(id);

    res.status(204).send();
}

export async function getStatistics(
    req: Request, res: Response
) {

    res.json(await service.getStatistics());
}
