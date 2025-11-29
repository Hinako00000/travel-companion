export interface Trip {
    id: string;
    destination: string;
    dates: {
        start: string;
        end: string;
    };
    image_url?: string;
    companions?: string[];
}

export interface BudgetCategory {
    name: string;
    planned: number;
    actual: number;
}

export interface Budget {
    trip_id: string;
    total: number;
    spent: number;
    remaining: number;
    categories: BudgetCategory[];
}

export interface Transaction {
    id: string;
    date: string;
    merchant: string;
    amount: number;
    category: string;
    source: string;
    note?: string;
}

export interface TimelineEvent {
    id: string;
    type: 'transaction' | 'highlight' | 'summary' | 'limitless';
    date: string;
    title: string;
    description?: string;
    amount?: number;
    category?: string;
    icon?: string; // Lucide icon name or similar
}

export interface TimelineDay {
    date: string;
    events: TimelineEvent[];
}

export interface TodaySuggestion {
    title: string;
    description: string;
    bullets: string[];
    type: 'balanced' | 'budget-tight' | 'splurge';
}
