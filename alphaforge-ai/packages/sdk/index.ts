// Auto-generated SDK client interface placeholder
export class AlphaForgeClient {
    constructor(private baseUrl: string = "http://localhost:8000") { }

    async getHealth() {
        const response = await fetch(`${this.baseUrl}/health`);
        if (!response.ok) throw new Error("Backend offline");
        return response.json();
    }
}
