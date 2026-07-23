export class PlatformError extends Error {
    constructor(
        public readonly code: string,
        message: string,
        public readonly details?: any
    ) {
        super(message);
        this.name = "PlatformError";
        Object.setPrototypeOf(this, PlatformError.prototype);
    }
}

export class ValidationError extends PlatformError {
    constructor(message: string, details?: any) {
        super("VALIDATION_ERROR", message, details);
        this.name = "ValidationError";
    }
}

export class ResourceNotFoundError extends PlatformError {
    constructor(message: string) {
        super("RESOURCE_NOT_FOUND", message);
        this.name = "ResourceNotFoundError";
    }
}

export function validateInput(val: string): boolean {
    return val.trim().length > 0;
}

export const CONSTANTS = {
    DEFAULT_PORT: 8000,
    MAX_RETRIES: 5,
    TIMEOUT_MS: 30000,
    SYSTEM_ACCOUNT: "SYSTEM_GATEWAY",
};
