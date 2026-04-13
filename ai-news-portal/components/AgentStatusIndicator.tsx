"use client";

interface AgentStatusIndicatorProps {
    status?: 'working' | 'idle' | 'error' | 'rate_limited';
}

export function AgentStatusIndicator({ status = 'idle' }: AgentStatusIndicatorProps) {
    const getStatusStyles = () => {
        switch (status) {
            case 'working':
                return 'bg-green-500 animate-pulse shadow-green-500/50 shadow-lg';
            case 'rate_limited':
                return 'bg-yellow-500 animate-pulse shadow-yellow-500/50 shadow-md';
            case 'error':
                return 'bg-red-500 shadow-red-500/30 shadow-md';
            default:
                return 'bg-gray-600';
        }
    };

    return (
        <span
            className={`inline-block h-2 w-2 rounded-full ${getStatusStyles()}`}
            title={status === 'working' ? 'Agent is working' : status === 'rate_limited' ? 'Rate limited' : status === 'error' ? 'Error' : 'Idle'}
        />
    );
}
