
import { EmployeeRepository }
    from "../repositories/employee.repository";

import {
    EmployeeInput,
    EmployeeFilters
} from "../types/employee.types";

import { AppError } from "../utils/app-error";

export class EmployeeService {

    private repository = new EmployeeRepository();

    async getEmployees(filters: EmployeeFilters) {
        return this.repository.findAll(filters);
    }

    async getEmployee(id: number) {

        const employee =
            await this.repository.findById(id);

        if (!employee) {
            throw new AppError(
                404, "Employee not found"
            );
        }

        return employee;
    }

    async createEmployee(data: EmployeeInput) {

        const existing =
            await this.repository.findByEmail(data.email);

        if (existing) {
            throw new AppError(
                409, "Employee email already exists"
            );
        }

        return this.repository.create(data);
    }

    async updateEmployee(
        id: number,
        data: EmployeeInput
    ) {

        await this.getEmployee(id);

        const existing =
            await this.repository.findByEmail(data.email);

        if (existing && existing.id !== id) {
            throw new AppError(
                409, "Employee email already exists"
            );
        }

        const employee =
            await this.repository.update(id, data);

        if (!employee) {
            throw new AppError(
                404, "Employee not found"
            );
        }

        return employee;
    }

    async deleteEmployee(id: number) {

        const deleted =
            await this.repository.delete(id);

        if (!deleted) {
            throw new AppError(
                404, "Employee not found"
            );
        }
    }

    async getStatistics() {
        return this.repository.getStatistics();
    }
}
