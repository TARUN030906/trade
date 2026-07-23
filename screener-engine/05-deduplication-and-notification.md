# Market Screener & Intelligent Alert Platform — Deduplication & Notification

> Alert deduplication logic, rate limiting rules, priority queues, and delivery pipelines.

---

## 1. Alert Deduplication & Cooldown Rules

To prevent users from being overwhelmed by duplicate notifications (e.g. price crossing a trigger level back and forth), the system filters alerts through a **Deduplication Engine**:

```
                       [ Incoming Unfiltered Alert ]
                                     │
                                     ▼
                      [ Check Active Cooldown Cache ]
                        (Redis DB 13 lookup search)
                                     │
       ┌─────────────────────────────┴─────────────────────────────┐
       ▼ (Has active cooldown?)                                    ▼ (No active cooldown?)
 [ Block Duplicate Alert ]                                   [ Dispatch Alert to User ]
  - Logging stats only                                        - Update cooldown keys
                                                              - Push notifications
```

### Rate Limiting & Cooldown Levels
- **Price Threshold Alerts**: Cooldown period of 15 minutes per strike price.
- **Indicator Crossovers (e.g. RSI crossing 70)**: Cooldown period of 1 bar duration (e.g. 15 minutes on a 15m chart).
- **Pattern Detections (e.g. Double Bottom)**: Cooldown period of 1 hour.
- **Risk Alerts (e.g. Margin warning)**: Grouped and escalated if unresolved after 5 minutes.

---

## 2. Notification Dispatching Options

The `NotificationManager` routes approved alerts to active user connections:

- **In-App Notification**: Published to active dashboard workspaces through WebSocket connections.
- **Desktop Notification**: Utilizes standard browser Notification API triggers.
- **Delivery Channels (Extensions)**:
  - **Email Exporter**: Scheduled summaries (planned).
  - **Webhooks**: Configurable triggers for user endpoints (planned).
  - **Mobile Push**: Firebase Cloud Messaging (FCM) hooks (planned).

---

## 3. Playback Controls (Snooze & Acknowledgment)

- **Snooze Status**: Users can mute alerts on specific symbols or strategies for a set duration (e.g., 30m, 1h, 1D).
- **Acknowledgment Log**: Marks alerts as read in the user profile state, pausing repeat notifications.
- **Expiration**: Alerts automatically expire from active displays after 1 day and are archived in the historical logs database.
