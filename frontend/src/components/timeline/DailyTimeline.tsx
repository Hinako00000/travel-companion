import React from 'react';
import { TimelineDay } from '@/types/trip';
import { TimelineDayCard } from './TimelineDayCard';

interface DailyTimelineProps {
    days: TimelineDay[];
}

export const DailyTimeline: React.FC<DailyTimelineProps> = ({ days }) => {
    return (
        <div className="relative">
            {/* Vertical line background */}
            <div className="absolute left-[27px] top-4 bottom-0 w-px bg-zinc-200 dark:bg-zinc-800 -z-10" />

            <div className="space-y-2">
                {days.map(day => (
                    <TimelineDayCard key={day.date} day={day} />
                ))}
            </div>
        </div>
    );
};
