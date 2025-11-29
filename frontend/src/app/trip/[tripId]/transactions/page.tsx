import React from 'react';
import { Transaction } from '@/types/trip';
import { ArrowLeft, Search, Filter } from 'lucide-react';
import Link from 'next/link';
import { TimelineEventItem } from '@/components/timeline/TimelineEventItem';

// Mock data
const MOCK_TRANSACTIONS: Transaction[] = [
    { id: '1', date: '2025-11-01', merchant: 'Narita Express', amount: 3070, category: 'Transport', source: 'gmail' },
    { id: '2', date: '2025-11-01', merchant: '7-Eleven', amount: 850, category: 'Food', source: 'limitless', note: 'Snacks and water' },
    { id: '3', date: '2025-11-02', merchant: 'Tokyo Tower', amount: 1200, category: 'Entertainment', source: 'gmail' },
    { id: '4', date: '2025-11-02', merchant: 'Ichiran Ramen', amount: 1480, category: 'Food', source: 'limitless' },
    { id: '5', date: '2025-11-03', merchant: 'Suica Charge', amount: 5000, category: 'Transport', source: 'gmail' },
    { id: '6', date: '2025-11-03', merchant: 'Uniqlo', amount: 12900, category: 'Shopping', source: 'gmail' },
];

export default function TransactionsPage({ params }: { params: { tripId: string } }) {
    return (
        <div className="min-h-screen bg-zinc-50 dark:bg-black pb-20">
            <div className="max-w-3xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
                <div className="mb-6">
                    <Link href={`/trip/${params.tripId}`} className="inline-flex items-center text-sm text-zinc-500 hover:text-zinc-900 dark:hover:text-zinc-100 transition-colors">
                        <ArrowLeft className="w-4 h-4 mr-1" />
                        Back to Dashboard
                    </Link>
                    <div className="flex justify-between items-center mt-4">
                        <h1 className="text-2xl font-bold text-zinc-900 dark:text-zinc-100">Transactions</h1>
                        <div className="flex gap-2">
                            <button className="p-2 bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-lg text-zinc-500 hover:text-zinc-900 dark:hover:text-zinc-100">
                                <Search className="w-5 h-5" />
                            </button>
                            <button className="p-2 bg-white dark:bg-zinc-900 border border-zinc-200 dark:border-zinc-800 rounded-lg text-zinc-500 hover:text-zinc-900 dark:hover:text-zinc-100">
                                <Filter className="w-5 h-5" />
                            </button>
                        </div>
                    </div>
                </div>

                <div className="bg-white dark:bg-zinc-900 rounded-xl shadow-sm border border-zinc-100 dark:border-zinc-800 overflow-hidden">
                    <div className="divide-y divide-zinc-100 dark:divide-zinc-800">
                        {MOCK_TRANSACTIONS.map((tx) => (
                            <div key={tx.id} className="p-4 hover:bg-zinc-50 dark:hover:bg-zinc-800/50 transition-colors">
                                <TimelineEventItem event={{
                                    id: tx.id,
                                    type: 'transaction',
                                    date: tx.date,
                                    title: tx.merchant,
                                    description: tx.note || tx.source,
                                    amount: tx.amount,
                                    category: tx.category,
                                    icon: 'credit-card'
                                }} />
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        </div>
    );
}
