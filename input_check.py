# Typed values of a settings window. What is not a number is marked where it stands, named above the buttons,
# and the window does not close with it. A value beyond a standard is not refused, that is only a warning
from PySide6.QtCore import QObject, Qt, QTimer
from PySide6.QtGui import QColor

import design_look
import messages
import number_format


class InputCheck(QObject):
    # The message stands in the layout of the window right above its buttons
    def __init__(self, window, lan, layout, footer):
        super().__init__(window)
        self.lan = lan or {}
        self.fields = []
        self.tables = []
        self.isCheckScheduled = False
        self.message = messages.PanelMessage(messages.KIND_ERROR)
        self.message.hide()
        layout.insertWidget(layout.indexOf(footer), self.message)

    # A field is checked when it is left, not with every key. The minimum itself is allowed
    def addField(self, field, name, minimum=None, isWhole=False, show=None, parse=number_format.parseInput):
        self.fields.append((field, name.split(" [")[0].rstrip(":"), minimum, isWhole, show, parse))
        field.editingFinished.connect(self.refresh)
        # A mark goes away as soon as the value is right again
        field.textChanged.connect(lambda _text, changed=field: self.refresh()
                                  if changed.property("state") == "error" else None)

    # Columns that hold numbers, a row with nothing in its key columns is left out as it always was
    def addTable(self, table, name, columns, keyColumns=None, optionalColumns=(), show=None,
                 parse=number_format.parseInput):
        self.tables.append((table, name, tuple(columns), tuple(keyColumns or columns), tuple(optionalColumns), show, parse))
        table.itemChanged.connect(lambda item: self.scheduleRefresh())
        table.model().rowsRemoved.connect(lambda *_: self.scheduleRefresh())

    # A page that was removed from the window no longer holds it open
    def forget(self, page):
        self.fields = [entry for entry in self.fields if not page.isAncestorOf(entry[0])]
        self.tables = [entry for entry in self.tables if not page.isAncestorOf(entry[0])]
        self.refresh()

    def scheduleRefresh(self):
        if not self.isCheckScheduled:
            self.isCheckScheduled = True
            QTimer.singleShot(0, self, self.refresh)

    # Words for a text that cannot be used as a number, empty when it can
    def textProblem(self, text, parse, minimum=None, isWhole=False, isOptional=False):
        if not text.strip():
            return "" if isOptional else self.lan.get("inputMissing", "a number is missing")
        try:
            value = parse(text)
            if value is None or value != value or abs(value) == float("inf"):
                raise ValueError(text)
        except ValueError:
            return self.lan.get("inputNotNumber", "“{text}” is not a number").format(text=text.strip())
        if isWhole and value != int(value):
            return self.lan.get("inputNotWhole", "“{text}” is not a whole number").format(text=text.strip())
        if minimum is not None and value < minimum:
            return self.lan.get("inputTooSmall", "the smallest possible value is {limit}").format(
                limit=number_format.inputText(minimum))
        return ""

    # Every problem as (words, function that shows the place)
    def problems(self):
        found = []
        for field, name, minimum, isWhole, show, parse in self.fields:
            problem = self.textProblem(field.text(), parse, minimum, isWhole)
            self.markField(field, problem)
            if problem:
                found.append((f"{name}: {problem}", lambda field=field, show=show: self.goToField(field, show)))
        for table, name, columns, keyColumns, optionalColumns, show, parse in self.tables:
            table.blockSignals(True)
            for row in range(table.rowCount()):
                texts = {column: table.item(row, column).text() if table.item(row, column) else ""
                         for column in {*columns, *keyColumns}}
                isBlank = not any(texts[column].strip() for column in keyColumns)
                for column in columns:
                    problem = "" if isBlank else self.textProblem(
                        texts[column], parse, isOptional=column in optionalColumns)
                    self.markCell(table.item(row, column), problem)
                    if problem:
                        place = self.lan.get("inputPlace", "{table}, row {row}, {column}").format(
                            table=name, row=row + 1, column=table.horizontalHeaderItem(column).text().split(" [")[0])
                        found.append((f"{place}: {problem}", lambda table=table, row=row, column=column, show=show:
                                      self.goToCell(table, row, column, show)))
            table.blockSignals(False)
        return found

    def refresh(self):
        self.isCheckScheduled = False
        found = self.problems()
        if found:
            moreText = ("" if len(found) == 1 else
                        self.lan.get("inputMore", "Other values to correct: {count}").format(count=len(found) - 1))
            self.message.setTexts(found[0][0], moreText)
        self.message.setVisible(bool(found))
        return found

    # True when every value can be used, otherwise the cursor goes to the first one that cannot
    def confirm(self):
        found = self.refresh()
        if found:
            found[0][1]()
        return not found

    def markField(self, field, problem):
        state = "error" if problem else None
        if field.property("state") == state:
            return
        field.setProperty("state", state)
        field.setToolTip(problem)
        field.style().unpolish(field)
        field.style().polish(field)

    def markCell(self, item, problem):
        if item is None or item.toolTip() == problem:
            return
        item.setToolTip(problem)
        # The style of the table owns the ground of a cell, the sign and the colour of the text are free
        item.setData(Qt.ItemDataRole.DecorationRole, messages.signIcon(messages.KIND_ERROR) if problem else None)
        item.setData(Qt.ItemDataRole.ForegroundRole,
                     QColor(design_look.currentTokens()["error"]) if problem else None)

    def goToField(self, field, show):
        if show is not None:
            show()
        field.setFocus()
        field.selectAll()

    def goToCell(self, table, row, column, show):
        if show is not None:
            show()
        table.setFocus()
        table.setCurrentCell(row, column)
