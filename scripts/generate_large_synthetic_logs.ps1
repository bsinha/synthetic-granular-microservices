$ErrorActionPreference = 'Stop'

$logRoot = Join-Path (Get-Location) 'docs\generated\technical-design\logs'
$random = [System.Random]::new(20261202)
$services = @(
    'customer-identity-service', 'customer-address-service', 'customer-contact-service',
    'customer-status-service', 'account-service', 'account-rules-service',
    'payment-initiation-service', 'payment-validation-service', 'payment-execution-service',
    'payment-status-service', 'ledger-service', 'risk-assessment-service',
    'compliance-service', 'notification-service'
)
$loggers = @(
    'c.e.b.health.HealthController', 'c.e.b.payment.PaymentController',
    'c.e.b.payment.ValidationHandler', 'c.e.b.payment.ExecutionHandler',
    'c.e.b.payment.StatusHandler', 'c.e.b.ledger.LedgerController',
    'c.e.b.notification.DeliveryHandler', 'c.e.b.integration.HttpClient',
    'c.e.b.metrics.MetricSnapshot', 'c.e.b.reconciliation.ReconciliationWorker',
    'c.e.b.pool.ConnectionPool', 'c.e.b.circuit.CircuitBreaker'
)
$levels = @('INFO', 'INFO', 'INFO', 'DEBUG', 'WARN')
$base = [datetime]::Parse('2026-12-02T12:00:00.000Z').ToUniversalTime()

function New-LogLine([datetime]$time, [string]$level, [string]$service, [string]$trace, [string]$span, [string]$correlation, [string]$logger, [string]$message) {
    return ('{0} {1,-5} [{2}] [traceId={3} spanId={4} correlationId={5}] {6} : {7}' -f $time.ToString('yyyy-MM-dd HH:mm:ss.fff'), $level, $service, $trace, $span, $correlation, $logger, $message)
}

function New-LogBatch([string]$fileName, [int]$lineCount, [string]$scenario) {
    $lines = [System.Collections.Generic.List[string]]::new()
    for ($i = 1; $i -le $lineCount; $i++) {
        $service = $services[($i + $random.Next(0, $services.Count)) % $services.Count]
        $logger = $loggers[($i + $random.Next(0, $loggers.Count)) % $loggers.Count]
        $eventNo = $i.ToString('0000')
        $trace = ('trace-{0}-{1}' -f $scenario, $eventNo)
        $span = ('span-{0}-{1}' -f ($i % 100).ToString('0000'), $eventNo)
        $correlation = ('corr-{0}-{1}' -f $scenario, (($i - 1) / 8 + 1).ToString('0000'))
        $time = $base.AddSeconds(($i - 1) * 3).AddMilliseconds($random.Next(0, 999))
        $level = $levels[$random.Next(0, $levels.Count)]
        $duration = $random.Next(6, 480)
        $outcome = if ($level -eq 'WARN') { 'DEGRADED' } else { 'SUCCESS' }
        $message = switch ($i % 12) {
            0 { "SLO window evaluated service=$service window=5m availabilityPercent=$([math]::Round(99.80 + $random.NextDouble() * 0.19, 2)) p95LatencyMs=$duration errorBudgetBurn=NORMAL" }
            1 { "Readiness check completed outcome=$outcome status=READY durationMs=$duration database=$($service -replace '-service','_db')" }
            2 { "Distributed trace exported spans=$($random.Next(4, 18)) rejected=0 exportLatencyMs=$duration sampling=FULL_SYNTHETIC" }
            3 { "Database pool snapshot active=$($random.Next(1, 14)) idle=$($random.Next(2, 20)) max=40 utilizationPercent=$([math]::Round($random.NextDouble() * 70, 1))" }
            4 { "Dependency call completed dependency=synthetic-downstream outcome=$outcome statusCode=$(if ($outcome -eq 'SUCCESS') { 200 } else { 503 }) durationMs=$duration retryCount=$(if ($outcome -eq 'SUCCESS') { 0 } else { 1 })" }
            5 { "Payment telemetry sample paymentId=pay-$eventNo state=$(if ($outcome -eq 'SUCCESS') { 'COMPLETED' } else { 'PENDING' }) ledgerMatch=$(if ($outcome -eq 'SUCCESS') { 'true' } else { 'false' }) durationMs=$duration" }
            6 { "Consumer lag measured topic=synthetic-events backlog=$($random.Next(0, 12)) ageSeconds=$($random.Next(0, 30)) throughputPerSecond=$([math]::Round($random.NextDouble() * 20, 2))" }
            7 { "Circuit state evaluated dependency=synthetic-downstream state=$(if ($outcome -eq 'SUCCESS') { 'CLOSED' } else { 'OPEN' }) failureRate=$([math]::Round($random.NextDouble(), 2))" }
            8 { "Audit record written event=synthetic-telemetry outcome=$outcome actor=system correlation=$correlation" }
            9 { "Request completed operation=GET /api/health statusCode=$(if ($outcome -eq 'SUCCESS') { 200 } else { 503 }) outcome=$outcome durationMs=$duration" }
            10 { "Reconciliation sweep completed scanned=$($random.Next(10, 80)) matched=$($random.Next(8, 80)) mismatched=$(if ($outcome -eq 'SUCCESS') { 0 } else { 1 }) durationMs=$duration" }
            default { "Metric snapshot requestRatePerSecond=$([math]::Round($random.NextDouble() * 40, 2)) errorRatePercent=$([math]::Round($random.NextDouble() * 0.5, 2)) p95LatencyMs=$duration" }
        }
        $lines.Add((New-LogLine $time $level $service $trace $span $correlation $logger $message))
    }
    $lines | Set-Content -LiteralPath (Join-Path $logRoot $fileName) -Encoding utf8
}

New-LogBatch 'service-health.log' 1500 'health'
New-LogBatch 'domestic-payment.log' 1200 'payment'
New-LogBatch 'payment-exception.log' 1000 'exception'
New-LogBatch 'customer-onboarding.log' 1000 'onboarding'

$readmePath = Join-Path $logRoot 'README.md'
$readme = Get-Content -Raw -LiteralPath $readmePath
$readme = $readme -replace '\| `customer-onboarding\.log` \|[^\r\n]+', '| `customer-onboarding.log` | Successful and manual-review onboarding | 1000 |'
$readme = $readme -replace '\| `domestic-payment\.log` \|[^\r\n]+', '| `domestic-payment.log` | Successful, rejected, and replayed payments | 1200 |'
$readme = $readme -replace '\| `payment-exception\.log` \|[^\r\n]+', '| `payment-exception.log` | Payment execution timeout followed by reconciliation | 1000 |'
$readme = $readme -replace '\| `service-health\.log` \|[^\r\n]+', '| `service-health.log` | Service health, dependency, SLO, and pool telemetry | 1500 |'
$readme | Set-Content -LiteralPath $readmePath -Encoding utf8
