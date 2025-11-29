import React from 'react';
import { getTripContext, getTripBudget } from '@/lib/mcp';
import { TripOverviewCard } from '@/components/trip/TripOverviewCard';
import { TodaySuggestionCard } from '@/components/trip/TodaySuggestionCard';
import { DailyTimeline } from '@/components/timeline/DailyTimeline';
import { MarkdownRenderer } from '@/components/ui/MarkdownRenderer';
import { getTripTimeline } from '@/lib/timeline';
import { Trip, Budget, Transaction } from '@/types/trip';

// Mock data for now since we don't have full data flow yet
const MOCK_TRANSACTIONS: Transaction[] = [
    { id: '1', date: '2025-11-01', merchant: 'Narita Express', amount: 3070, category: 'Transport', source: 'gmail' },
    { id: '2', date: '2025-11-01', merchant: '7-Eleven', amount: 850, category: 'Food', source: 'limitless', note: 'Snacks and water' },
    { id: '3', date: '2025-11-02', merchant: 'Tokyo Tower', amount: 1200, category: 'Entertainment', source: 'gmail' },
    { id: '4', date: '2025-11-02', merchant: 'Ichiran Ramen', amount: 1480, category: 'Food', source: 'limitless' },
];

export default async function TripPage({ params }: { params: { tripId: string } }) {
    // In a real app, we'd fetch these in parallel
    // const context = await getTripContext(params.tripId);
    // const budgetData = await getTripBudget(params.tripId);

    // Using mock data for the "web app" feel demonstration
    const trip: Trip = {
        id: params.tripId,
        destination: 'Tokyo, Japan',
        dates: { start: '2025-11-01', end: '2025-11-10' },
        companions: ['Yuki', 'Hina'],
    };

    const budget: Budget = {
        trip_id: params.tripId,
        total: 150000,
        spent: 45000,
        remaining: 105000,
        categories: [
            { name: 'Food', planned: 50000, actual: 15000 },
            { name: 'Transport', planned: 30000, actual: 8000 },
            { name: 'Accommodation', planned: 50000, actual: 20000 },
            { name: 'Shopping', planned: 20000, actual: 2000 },
        ]
    };

    const timelineDays = getTripTimeline(trip, MOCK_TRANSACTIONS);

    const preferencesMd = `
# Preferences
- **Food**: Loves sushi and ramen. Avoids spicy food.
- **Pace**: Moderate. Likes to start early but rest in the afternoon.
- **Interests**: Anime, Tech, History.
  `;

    const highlightsMd = `
# Highlights
- **Tokyo Tower**: Great view at sunset.
- **Shibuya Crossing**: Chaotic but iconic.
  `;

    return (
        <div className="min-h-screen bg-zinc-50 dark:bg-black pb-20">
            <div className="max-w-3xl mx-auto px-4 py-6 sm:px-6 lg:px-8">

                {/* Trip Overview */}
                <section className="mb-8">
                    <TripOverviewCard trip={trip} budget={budget} />
                </section>

                {/* Today's Suggestions */}
                <section className="mb-8">
                    <h2 className="text-lg font-semibold text-zinc-900 dark:text-zinc-100 mb-4 px-1">
                        Today's Suggestions
                    </h2>
                    <TodaySuggestionCard trip={trip} budget={budget} />
                </section>

                <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                    {/* Main Timeline */}
                    <div className="lg:col-span-2">
                        <h2 className="text-lg font-semibold text-zinc-900 dark:text-zinc-100 mb-4 px-1">
                            Timeline
                        </h2>
                        <DailyTimeline days={timelineDays} />
                    </div>

                    {/* Sidebar / Info Cards */}
                    <div className="space-y-8">
                        <div className="bg-white dark:bg-zinc-900 rounded-xl p-6 shadow-sm border border-zinc-100 dark:border-zinc-800">
                            <MarkdownRenderer content={preferencesMd} />
                        </div>

                        <div className="bg-white dark:bg-zinc-900 rounded-xl p-6 shadow-sm border border-zinc-100 dark:border-zinc-800">
                            <MarkdownRenderer content={highlightsMd} />
                        </div>
                    </div>
                </div>

            </div>
        </div>
    );
}
