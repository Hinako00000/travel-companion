import { Trip, Budget, TodaySuggestion } from '@/types/trip';

export function buildTodaySuggestion(trip: Trip, budget: Budget): TodaySuggestion | null {
    const today = new Date();
    const startDate = new Date(trip.dates.start);
    const endDate = new Date(trip.dates.end);

    // Check if trip is active
    if (today < startDate || today > endDate) {
        return null;
    }

    const percentUsed = (budget.spent / budget.total);
    const daysTotal = (endDate.getTime() - startDate.getTime()) / (1000 * 3600 * 24);
    const daysPassed = (today.getTime() - startDate.getTime()) / (1000 * 3600 * 24);
    const percentTime = daysPassed / daysTotal;

    // Simple logic for suggestion type
    let type: TodaySuggestion['type'] = 'balanced';
    if (percentUsed > percentTime + 0.1) {
        type = 'budget-tight';
    } else if (percentUsed < percentTime - 0.1) {
        type = 'splurge';
    }

    if (type === 'budget-tight') {
        return {
            title: "Budget is running a bit hot",
            description: `You've used ${Math.round(percentUsed * 100)}% of your budget but only ${Math.round(percentTime * 100)}% of the trip has passed.`,
            bullets: [
                "Consider a free walking tour today.",
                "Look for 'senbero' (1000 yen drunk) spots for dinner.",
                "Avoid shopping malls for now."
            ],
            type
        };
    } else if (type === 'splurge') {
        return {
            title: "You're under budget!",
            description: "You have some extra room in your budget. Treat yourself today?",
            bullets: [
                "Maybe upgrade your dinner plans?",
                "Check out that paid museum exhibit.",
                "Buy some nice souvenirs."
            ],
            type
        };
    } else {
        return {
            title: "On track",
            description: "Your spending is perfectly aligned with your schedule. Keep it up!",
            bullets: [
                "Stick to your planned activities.",
                "Enjoy the day without worry.",
                "Remember to log your lunch."
            ],
            type
        };
    }
}
