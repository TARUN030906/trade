export type AlertPriority = 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW' | 'INFO';

export type AlertStatus =
    | 'CREATED'
    | 'TRIGGERED'
    | 'ACKNOWLEDGED'
    | 'SNOOZED'
    | 'RESOLVED'
    | 'EXPIRED'
    | 'ARCHIVED';

export type ConditionEvaluationStatus = 'EVALUATED' | 'TRIGGERED' | 'FAILED';

export interface ConditionEvaluationResult {
    evaluation_id: string;
    rule_id: string;
    rule_version: string;
    instruments: string[];
    timeframes: string[];
    status: ConditionEvaluationStatus;
    triggered_conditions: string[];
    supporting_evidence: Record<string, any>;
    conflicting_evidence: Record<string, any>;
    confidence: number;
    priority: AlertPriority;
    timestamp: number;
    metadata: Record<string, any>;
}

export interface AlertConfig {
    id: string;
    name: string;
    expression: string;
    priority: AlertPriority;
    channels: string[];
    snooze_seconds: number;
    status: AlertStatus;
    created_at: number;
    updated_at: number;
}

export interface AlertOccurrence {
    id: string;
    alert_config_id: string;
    evaluation_result: ConditionEvaluationResult;
    triggered_at: number;
    acknowledged_at?: number;
    resolved_at?: number;
    snooze_until?: number;
    status: AlertStatus;
}

export interface ScreenerTemplate {
    id: string;
    name: string;
    rules: string[];
    watchlist_id?: string;
    instruments: string[];
    timeframes: string[];
    parameters: Record<string, any>;
    created_at: number;
}
