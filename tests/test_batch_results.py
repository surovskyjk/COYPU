from batch_results import BatchResultStore


def buildResult(variantId, status="ok"):
    return {"variantId": variantId, "variantIndex": 0, "spec": {}, "status": status,
            "errorText": "", "durationS": 0.1, "dataStorage": {}, "metrics": {}, "seriesForPlot": {}}


def testSetResultsAssignsStableLineForms():
    store = BatchResultStore()
    store.setResults([buildResult("v1"), buildResult("v2")])
    assert store.styleFor("v1") != store.styleFor("v2")
    assert store.styleFor("v1") == store.styleFor("v1")


def testResultById():
    store = BatchResultStore()
    store.setResults([buildResult("v1"), buildResult("v2")])
    assert store.resultById("v2")["variantId"] == "v2"
    assert store.resultById("missing") is None


def testSuccessfulResultsFiltersFailures():
    store = BatchResultStore()
    store.setResults([buildResult("v1", "ok"), buildResult("v2", "failed"), buildResult("v3", "cancelled")])
    assert [r["variantId"] for r in store.successfulResults()] == ["v1"]


def testIsEmptyAndClear():
    store = BatchResultStore()
    assert store.isEmpty()
    store.setResults([buildResult("v1")])
    assert not store.isEmpty()
    store.setBatchConfig({"configName": "test"})
    store.clear()
    assert store.isEmpty()
    assert store.batchConfig() == {}
