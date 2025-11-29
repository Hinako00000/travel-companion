import { Trip, Transaction, TimelineDay, TimelineEvent } from '@/types/trip';

export function getTripTimeline(trip: Trip, transactions: Transaction[]): TimelineDay[] {
    const days: TimelineDay[] = [];
    const startDate = new Date(trip.dates.start);
    const endDate = new Date(trip.dates.end);

    // Create a map of date string to events
    const eventsByDate: Record<string, TimelineEvent[]> = {};

    // Add transactions
    transactions.forEach(tx => {
        const date = tx.date; // Assuming YYYY-MM-DD
        if (!eventsByDate[date]) {
            eventsByDate[date] = [];
        }
        eventsByDate[date].push({
            id: tx.id,
            type: 'transaction',
            date: tx.date,
            title: tx.merchant,
            description: tx.note,
            amount: tx.amount,
            category: tx.category,
            icon: 'credit-card'
        });
    });

    // Iterate through each day of the trip
    const currentDate = new Date(startDate);
    while (currentDate <= endDate) {
        const dateStr = currentDate.toISOString().split('T')[0];
        const events = eventsByDate[dateStr] || [];

        // Add mock highlight if no events (just for demo)
        if (events.length === 0) {
            // Optional: Add some placeholder logic or leave empty
        }

        days.push({
            date: dateStr,
            events: events.sort((a, b) => {
                // Sort logic if we had time, for now just order of insertion
                return 0;
            })
        });

        currentDate.setDate(currentDate.getDate() + 1);
    }

    return days;
}
