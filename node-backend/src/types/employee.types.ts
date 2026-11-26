
export interface Employee {
    id: number;
    name: string;
    email: string;
    department: string;
    designation: string;
    salary: string;
    is_active: boolean;
    created_at: Date;
    updated_at: Date;
}

export interface EmployeeInput {
    name: string;
    email: string;
    department: string;
    designation: string;
    salary: number;
    is_active: boolean;
}

export interface EmployeeFilters {
    page: number;
    limit: number;
    search?: string;
    department?: string;
    sort: "id" | "name" | "salary" | "created_at";
    order: "asc" | "desc";
}
