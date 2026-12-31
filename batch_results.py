# Holds the results of the most recently run batch, deliberately outside MainWindow.dataStorage
import plot_widgets


class BatchResultStore:
    def __init__(self):
        self.resultList = []
        self.configData = {}
        self.styleAssignments = {}

    def setResults(self, results):
        self.resultList = list(results)
        self.styleAssignments = {}
        for index, result in enumerate(self.resultList):
            self.styleAssignments[result["variantId"]] = f"variant{index % plot_widgets.VARIANT_FORM_COUNT}"

    def results(self):
        return self.resultList

    def resultById(self, variantId):
        for result in self.resultList:
            if result["variantId"] == variantId:
                return result
        return None

    def successfulResults(self):
        return [result for result in self.resultList if result["status"] == "ok"]

    # Key of the line form the variant is drawn with
    def styleFor(self, variantId):
        return self.styleAssignments.get(variantId, "variant0")

    def isEmpty(self):
        return len(self.resultList) == 0

    def clear(self):
        self.resultList = []
        self.configData = {}
        self.styleAssignments = {}

    def batchConfig(self):
        return self.configData

    def setBatchConfig(self, configData):
        self.configData = configData
