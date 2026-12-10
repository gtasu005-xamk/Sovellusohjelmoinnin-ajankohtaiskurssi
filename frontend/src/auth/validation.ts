export type FieldName = "email" | "password" | "display_name";
export type FieldErrors = Partial<Record<FieldName, string>>;
export type ValidationError = {loc: (string | number)[]; msg: string};

export function validateRegister(email: string, password: string, displayName: string): FieldErrors {
    const errors: FieldErrors = {};
    if (!email.trim()) errors.email = "Sähköposti on pakollinen";
    if (!password) errors.password = "Salasana on pakollinen";
    if (!displayName.trim()) errors.display_name = "Nimimerkki on pakollinen";
    return errors;
}

export function mapValidationErrors(detail: ValidationError[]): FieldErrors {
    const errors: FieldErrors = {};
    for (const item of detail) {
        const field = item.loc[item.loc.length - 1];
        if (field === "email" || field === "password" || field === "display_name") {
            errors[field] = item.msg;
        }
    }
    return errors;
}
