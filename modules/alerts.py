import time

class AlertManager:
    def __init__(self):
        self.rules = []
        self.active_alerts = {}
        self.on_alert = None
        self.on_resolved = None
    
    def add_rule(self, rule):
        """Add alert rule"""
        self.rules.append(rule)
    
    def evaluate(self, reading):
        """Evaluate reading against all rules"""
        now = time.time() * 1000
        
        for rule in self.rules:
            metric = rule['metric']
            value = reading.get(metric)
            
            if value is None:
                continue
            
            triggered = self._check_condition(value, rule['condition'], rule['threshold'])
            alert_id = f"{rule['id']}_{reading.get('deviceId', 'default')}"
            
            if triggered and alert_id not in self.active_alerts:
                # New alert
                alert = {
                    'id': alert_id,
                    'rule': rule,
                    'triggeredAt': now,
                    'reading': reading
                }
                self.active_alerts[alert_id] = alert
                
                if self.on_alert:
                    self.on_alert(alert)
            
            elif not triggered and alert_id in self.active_alerts:
                # Alert resolved
                alert = self.active_alerts[alert_id]
                del self.active_alerts[alert_id]
                
                if self.on_resolved:
                    self.on_resolved(alert)
    
    def _check_condition(self, value, condition, threshold):
        """Check if condition is met"""
        if condition == 'above':
            return value > threshold
        elif condition == 'below':
            return value < threshold
        elif condition == 'outside':
            return value < threshold[0] or value > threshold[1]
        elif condition == 'inside':
            return value >= threshold[0] and value <= threshold[1]
        return False
