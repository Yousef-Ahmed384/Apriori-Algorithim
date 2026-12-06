import html
import io
import os
import sys
from contextlib import redirect_stdout

import pandas as pd
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QDoubleSpinBox,
    QFileDialog,
    QFrame,
    QHeaderView,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QPlainTextEdit,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure

import app as apriori


class AnalysisWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Apriori Market Basket Analysis")
        self.resize(1360, 900)
        self.setMinimumSize(980, 700)

        self.dataset_path = None
        self.transactions = []
        self.frequent_items = {}
        self.association_rules = []
        self.strong_rules = []
        self.rule_lifts = {}
        self.analysis_completed = False

        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.setSpacing(12)
        self.tabs = QTabWidget()

        self.console = QPlainTextEdit()
        self.console.setReadOnly(True)
        self.console.setPlaceholderText(
            "Output from the existing Apriori functions will appear here."
        )

        self.dashboard_page = self._build_dashboard()
        self.dataset_page = self._build_dataset()
        self.analysis_page = self._build_analysis()
        self.results_page = self._build_results()
        self.tabs.addTab(self.dashboard_page, "Dashboard")
        self.tabs.addTab(self.dataset_page, "Dataset")
        self.tabs.addTab(self.analysis_page, "Analysis")
        self.tabs.addTab(self.results_page, "Results")
        layout.addWidget(self.tabs, 1)

        self.setCentralWidget(root)
        self.setStyleSheet(
            """
            * { font-family: \".AppleSystemUIFont\", \"Helvetica Neue\", sans-serif; font-size: 13px; color: #18243a; }
            QMainWindow, QWidget { background: #f3f6fb; }
            QMainWindow { background: #f3f6fb; }
            QLabel { background: transparent; }
            QTabWidget::pane { border: 1px solid #dce4ef; border-radius: 10px; background: #ffffff; top: -1px; }
            QTabBar { background: transparent; }
            QTabBar::tab { background: transparent; color: #65738b; padding: 12px 22px; margin: 3px 5px 0 0; border-bottom: 2px solid transparent; font-weight: 600; }
            QTabBar::tab:hover { color: #2457c5; background: #eaf0fa; border-radius: 7px 7px 0 0; }
            QTabBar::tab:selected { color: #2457c5; background: #ffffff; border: 1px solid #dce4ef; border-bottom: 2px solid #2457c5; border-radius: 8px 8px 0 0; }
            QGroupBox { background: #ffffff; border: 1px solid #dce4ef; border-radius: 10px; margin-top: 14px; padding: 18px 14px 14px 14px; font-weight: 650; }
            QGroupBox#summaryCard { border: 1px solid #d9e4f4; background: #ffffff; }
            QGroupBox::title { subcontrol-origin: margin; left: 13px; padding: 0 6px; color: #34435d; }
            QPushButton { background: #2457c5; color: #ffffff; border: 0; border-radius: 7px; padding: 10px 18px; font-weight: 650; }
            QPushButton:hover { background: #1d46a4; }
            QPushButton:pressed { background: #173980; }
            QPushButton:disabled { background: #b9c5d8; color: #f7f9fc; }
            QDoubleSpinBox { background: #ffffff; border: 1px solid #cfd9e7; border-radius: 6px; padding: 8px 10px; selection-background-color: #2457c5; }
            QDoubleSpinBox:focus { border: 1px solid #2457c5; }
            QLabel#summaryEyebrow { color: #2457c5; font-size: 12px; font-weight: 700; }
            QLabel#summaryHeadline { color: #18243a; font-size: 21px; font-weight: 700; }
            QLabel#summaryBody { color: #52627b; font-size: 13px; }
            QLabel#summarySectionTitle { color: #34435d; font-size: 12px; font-weight: 700; }
            QFrame#topItemsPanel { background: #f4f7fc; border: 1px solid #e4eaf3; border-radius: 9px; }
            QTableWidget, QPlainTextEdit { background: #ffffff; border: 1px solid #dce4ef; border-radius: 7px; gridline-color: #edf1f6; selection-background-color: #e6efff; selection-color: #18243a; }
            QTableWidget { alternate-background-color: #f8fafd; }
            QHeaderView::section { background: #f0f4f9; color: #45546d; border: 0; border-bottom: 1px solid #dce4ef; padding: 9px 8px; font-weight: 650; }
            QPlainTextEdit { padding: 9px; font-family: Menlo, Consolas, monospace; font-size: 12px; }
            QScrollBar:vertical { background: #f3f6fb; width: 10px; margin: 2px; }
            QScrollBar::handle:vertical { background: #c8d2e1; border-radius: 5px; min-height: 24px; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
            """
        )
        self._refresh_dashboard()

    def _build_dashboard(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        heading = QLabel("Apriori analysis at a glance")
        heading.setStyleSheet("font-size: 24px; font-weight: 700;")
        layout.addWidget(heading)
        layout.addWidget(
            QLabel(
                "Load a transaction dataset, select support and confidence "
                "thresholds, then explore the generated results."
            )
        )

        cards = QHBoxLayout()
        self.dataset_stat = self._stat_card("Dataset", "No dataset loaded")
        self.transaction_stat = self._stat_card("Transactions", "0")
        self.unique_item_stat = self._stat_card("Unique items", "—")
        self.itemset_stat = self._stat_card("Frequent itemsets", "—")
        self.rule_stat = self._stat_card("Strong rules", "—")
        for card in (
            self.dataset_stat,
            self.transaction_stat,
            self.unique_item_stat,
            self.itemset_stat,
            self.rule_stat,
        ):
            cards.addWidget(card)
        layout.addLayout(cards)

        summary = QGroupBox("Your data summary")
        summary.setObjectName("summaryCard")
        summary_layout = QHBoxLayout(summary)
        summary_layout.setContentsMargins(18, 20, 18, 18)
        summary_layout.setSpacing(22)

        overview = QWidget()
        overview_layout = QVBoxLayout(overview)
        overview_layout.setContentsMargins(0, 0, 0, 0)
        overview_layout.setSpacing(8)
        self.summary_eyebrow = QLabel("READY WHEN YOU ARE")
        self.summary_eyebrow.setObjectName("summaryEyebrow")
        self.summary_headline = QLabel("Upload a dataset to begin")
        self.summary_headline.setObjectName("summaryHeadline")
        self.summary_headline.setWordWrap(True)
        self.summary_label = QLabel(
            "After analysis, this space will summarize your transactions, "
            "unique items, frequent patterns, and rules."
        )
        self.summary_label.setObjectName("summaryBody")
        self.summary_label.setWordWrap(True)
        self.summary_levels_title = QLabel("FREQUENT ITEMSETS BY SIZE")
        self.summary_levels_title.setObjectName("summarySectionTitle")
        self.summary_breakdown_label = QLabel("Run an analysis to see the breakdown.")
        self.summary_breakdown_label.setWordWrap(True)
        overview_layout.addWidget(self.summary_eyebrow)
        overview_layout.addWidget(self.summary_headline)
        overview_layout.addWidget(self.summary_label)
        overview_layout.addSpacing(8)
        overview_layout.addWidget(self.summary_levels_title)
        overview_layout.addWidget(self.summary_breakdown_label)
        overview_layout.addStretch()
        summary_layout.addWidget(overview, 3)

        top_items_panel = QFrame()
        top_items_panel.setObjectName("topItemsPanel")
        top_items_layout = QVBoxLayout(top_items_panel)
        top_items_layout.setContentsMargins(16, 14, 16, 14)
        top_items_layout.setSpacing(8)
        top_items_title = QLabel("TOP FREQUENT ITEMS")
        top_items_title.setObjectName("summarySectionTitle")
        self.summary_top_items_label = QLabel(
            "Your most frequent items will appear here after analysis."
        )
        self.summary_top_items_label.setWordWrap(True)
        self.summary_top_items_label.setTextFormat(Qt.TextFormat.RichText)
        top_items_layout.addWidget(top_items_title)
        top_items_layout.addWidget(self.summary_top_items_label, 1)
        summary_layout.addWidget(top_items_panel, 2)
        layout.addWidget(summary)

        actions = QHBoxLayout()
        actions.addStretch()
        self.change_thresholds_button = QPushButton("Change thresholds")
        self.change_thresholds_button.setEnabled(False)
        self.change_thresholds_button.clicked.connect(
            lambda: self.tabs.setCurrentWidget(self.analysis_page)
        )
        self.view_results_button = QPushButton("View results")
        self.view_results_button.setEnabled(False)
        self.view_results_button.clicked.connect(
            lambda: self.tabs.setCurrentWidget(self.results_page)
        )
        actions.addWidget(self.change_thresholds_button)
        actions.addWidget(self.view_results_button)
        layout.addLayout(actions)
        layout.addStretch()
        return page

    @staticmethod
    def _stat_card(title, value):
        card = QGroupBox(title)
        card_layout = QVBoxLayout(card)
        value_label = QLabel(value)
        value_label.setWordWrap(True)
        value_label.setStyleSheet(
            "font-size: 20px; font-weight: 700; color: #2457c5;"
        )
        card_layout.addWidget(value_label)
        card.value_label = value_label
        return card

    def _build_dataset(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        heading = QLabel("Transaction dataset")
        heading.setStyleSheet("font-size: 22px; font-weight: 700;")
        layout.addWidget(heading)

        controls = QHBoxLayout()
        choose_button = QPushButton("Upload CSV or Excel")
        choose_button.clicked.connect(self._choose_dataset)
        controls.addWidget(choose_button)
        self.dataset_label = QLabel("No dataset selected")
        self.dataset_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        controls.addWidget(self.dataset_label, 1)
        layout.addLayout(controls)

        self.preview_table = QTableWidget()
        self.preview_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.preview_table.setAlternatingRowColors(True)
        self.preview_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        layout.addWidget(self.preview_table)
        self.preview_note = QLabel("Showing up to 200 rows.")
        layout.addWidget(self.preview_note)
        return page

    def _build_analysis(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        heading = QLabel("Analysis settings")
        heading.setStyleSheet("font-size: 22px; font-weight: 700;")
        layout.addWidget(heading)

        settings = QGroupBox("Minimum thresholds")
        settings_layout = QVBoxLayout(settings)
        settings_layout.addWidget(QLabel("Minimum support · 0 to 1 · 5 decimal places"))
        self.support_input = QDoubleSpinBox()
        self.support_input.setRange(0.0, 1.0)
        self.support_input.setDecimals(5)
        self.support_input.setSingleStep(0.05)
        self.support_input.setValue(0.2)
        settings_layout.addWidget(self.support_input)
        settings_layout.addWidget(QLabel("Minimum confidence · 0 to 1 · 5 decimal places"))
        self.confidence_input = QDoubleSpinBox()
        self.confidence_input.setRange(0.0, 1.0)
        self.confidence_input.setDecimals(5)
        self.confidence_input.setSingleStep(0.05)
        self.confidence_input.setValue(0.5)
        settings_layout.addWidget(self.confidence_input)
        self.run_button = QPushButton("Run Analysis")
        self.run_button.clicked.connect(self._run_analysis)
        self.run_button.setEnabled(False)
        settings_layout.addWidget(self.run_button)
        layout.addWidget(settings)

        self.analysis_status = QLabel(
            "Load a dataset before starting the analysis."
        )
        self.analysis_status.setWordWrap(True)
        layout.addWidget(self.analysis_status)
        layout.addStretch()
        return page

    def _build_results(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        heading = QLabel("Analysis results")
        heading.setStyleSheet("font-size: 22px; font-weight: 700;")
        layout.addWidget(heading)

        self.result_tabs = QTabWidget()
        self.itemsets_table = self._create_table(
            ["Size", "Frequent itemset", "Support"]
        )
        self.rules_table = self._create_table(
            ["Antecedent", "Consequent", "Confidence", "Rule lift"]
        )
        self.rules_table.setToolTip(
            "Rule lift = confidence ÷ support(consequent). Values above 1 indicate "
            "positive association; below 1 indicate negative association."
        )
        self.result_tabs.addTab(self.itemsets_table, "Frequent itemsets")
        self.result_tabs.addTab(self.rules_table, "Strong association rules")
        itemset_header = self.itemsets_table.horizontalHeader()
        itemset_header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        itemset_header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        itemset_header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        rules_header = self.rules_table.horizontalHeader()
        rules_header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        rules_header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        rules_header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        rules_header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)

        charts_page = QWidget()
        charts_layout = QHBoxLayout(charts_page)
        charts_layout.setContentsMargins(12, 12, 12, 12)
        charts_layout.setSpacing(16)
        self.support_canvas = self._create_chart_canvas()
        self.lift_canvas = self._create_chart_canvas()
        charts_layout.addWidget(self.support_canvas, 1)
        charts_layout.addWidget(self.lift_canvas, 1)
        self.result_tabs.addTab(charts_page, "Charts")
        self.result_tabs.addTab(self.console, "Console output")
        layout.addWidget(self.result_tabs, 1)
        return page

    @staticmethod
    def _create_table(headers):
        table = QTableWidget(0, len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.horizontalHeader().setStretchLastSection(True)
        table.horizontalHeader().setDefaultSectionSize(170)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(34)
        table.setWordWrap(False)
        return table

    @staticmethod
    def _create_chart_canvas():
        figure = Figure(figsize=(5, 2.8), tight_layout=True)
        canvas = FigureCanvasQTAgg(figure)
        canvas.axes = figure.add_subplot(111)
        return canvas

    def _choose_dataset(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select a transaction dataset",
            "",
            "Datasets (*.csv *.xls *.xlsx)",
        )
        if path:
            self._load_dataset(path)

    def _load_dataset(self, path):
        try:
            transactions = apriori.load(path)
            if path.lower().endswith(".csv"):
                preview = pd.read_csv(path).head(200)
            else:
                preview = pd.read_excel(path).head(200)
        except (ImportError, KeyError, OSError, ValueError) as error:
            QMessageBox.critical(self, "Could not load dataset", str(error))
            return

        if not transactions:
            QMessageBox.warning(
                self,
                "Dataset has no transactions",
                "The selected file contains no usable rows in its 'items' column. "
                "Add transaction rows and try again.",
            )
            return

        self.dataset_path = path
        self.run_button.setEnabled(True)
        self.transactions = transactions
        self.frequent_items = {}
        self.association_rules = []
        self.strong_rules = []
        self.rule_lifts = {}
        self.analysis_completed = False
        self.dataset_label.setText(path)
        self.change_thresholds_button.setEnabled(True)
        self.view_results_button.setEnabled(False)
        self.analysis_status.setText(
            f"Loaded {len(transactions)} transactions. Set thresholds and run analysis."
        )
        self._populate_table(self.preview_table, preview)
        self._clear_results()
        unique_item_count = len(set().union(*transactions))
        self.summary_eyebrow.setText("DATASET READY")
        self.summary_headline.setText("Your data is ready to explore")
        self.summary_label.setText(
            f"{os.path.basename(path)} contains {len(transactions):,} transactions "
            f"and {unique_item_count:,} unique items. Set your thresholds to "
            "discover frequent patterns."
        )
        self.summary_breakdown_label.setText("Run an analysis to see itemsets by size.")
        self.summary_top_items_label.setText(
            "Your most frequent items will appear here after analysis."
        )
        self._refresh_dashboard()
        self.tabs.setCurrentWidget(self.dataset_page)

    @staticmethod
    def _populate_table(table, dataframe):
        table.clearContents()
        table.setColumnCount(len(dataframe.columns))
        table.setRowCount(len(dataframe.index))
        table.setHorizontalHeaderLabels([str(column) for column in dataframe.columns])
        for row_index, row in enumerate(dataframe.itertuples(index=False, name=None)):
            for column_index, value in enumerate(row):
                text = "" if pd.isna(value) else str(value)
                item = QTableWidgetItem(text)
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                table.setItem(row_index, column_index, item)
        table.resizeColumnsToContents()

    def _run_analysis(self):
        if not self.dataset_path:
            QMessageBox.information(
                self, "Dataset required", "Upload a CSV or Excel dataset first."
            )
            self.tabs.setCurrentWidget(self.dataset_page)
            return

        min_support = self.support_input.value()
        min_confidence = self.confidence_input.value()
        self._clear_results()
        self.analysis_status.setText("Analysis is running…")
        self.summary_eyebrow.setText("WORKING")
        self.summary_headline.setText("Analyzing your transactions")
        self.summary_label.setText(
            "Frequent itemsets and association rules are being calculated "
            "with your selected thresholds."
        )
        self.summary_breakdown_label.setText("Itemset counts will appear here when complete.")
        self.summary_top_items_label.setText("Finding the most frequent items…")
        output = io.StringIO()
        try:
            with redirect_stdout(output):
                frequent_items = apriori.apriori_algo(
                    min_support, self.transactions
                )
                apriori.display_frequent_items(frequent_items)
                apriori.calculate_lift(frequent_items)
                print("+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++\n")
                association_rules = apriori.generate_association_rules(
                    frequent_items
                )
                print("\n+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++\n")
                strong_rules = apriori.generate_strong_rules(
                    association_rules, min_confidence, frequent_items
                )
        except (KeyError, TypeError, ValueError, ZeroDivisionError, OverflowError) as error:
            self.console.setPlainText(output.getvalue())
            self.analysis_status.setText(f"Analysis failed: {error}")
            self.summary_eyebrow.setText("REVIEW NEEDED")
            self.summary_headline.setText("This analysis could not finish")
            self.summary_label.setText(
                "Review the console output and adjust the dataset or thresholds, "
                "then run the analysis again."
            )
            self.summary_breakdown_label.setText("No completed itemset breakdown is available.")
            self.summary_top_items_label.setText("No results are available for this run.")
            self._refresh_dashboard()
            QMessageBox.critical(
                self,
                "Analysis failed",
                f"The existing Apriori functions could not complete this run.\n\n{error}",
            )
            return

        self.console.setPlainText(output.getvalue())
        self.frequent_items = frequent_items
        self.association_rules = association_rules
        self.strong_rules = strong_rules
        self.rule_lifts = self._calculate_rule_lifts(strong_rules, frequent_items)
        self.analysis_completed = True
        self._populate_results()
        self.analysis_status.setText(
            f"Analysis complete with support ≥ {min_support:g} and "
            f"confidence ≥ {min_confidence:g}."
        )
        self._update_analysis_summary(min_support, min_confidence)
        self.view_results_button.setEnabled(True)
        self._refresh_dashboard()
        self.tabs.setCurrentWidget(self.dashboard_page)

    def _update_analysis_summary(self, min_support, min_confidence):
        unique_items = set().union(*self.transactions) if self.transactions else set()
        frequent_count = sum(len(level) for level in self.frequent_items.values())
        level_counts = [
            f"<span style='color:#2457c5;font-weight:700'>{size}-item</span> "
            f"<span style='color:#18243a'>{len(level):,}</span>"
            for size, level in sorted(self.frequent_items.items())
        ]
        top_items = sorted(
            self.frequent_items.get(1, {}).items(),
            key=lambda entry: (-entry[1], sorted(entry[0])),
        )[:5]
        top_rows = []
        for rank, (itemset, support) in enumerate(top_items, start=1):
            item_name = html.escape(", ".join(sorted(itemset)))
            top_rows.append(
                "<tr>"
                f"<td style='color:#7b8aa1;padding:5px 10px 5px 0'>{rank:02d}</td>"
                f"<td style='color:#25344c;padding:5px 12px 5px 0'><b>{item_name}</b></td>"
                f"<td style='color:#2457c5;text-align:right;padding:5px 0'>{support:.4f}</td>"
                "</tr>"
            )
        if top_rows:
            top_content = (
                "<table style='width:100%;border-collapse:collapse'>"
                + "".join(top_rows)
                + "</table>"
            )
        else:
            top_content = (
                "<span style='color:#65738b'>No frequent single items at these thresholds.</span>"
            )

        self.summary_eyebrow.setText("ANALYSIS COMPLETE")
        self.summary_headline.setText("Here’s what your data revealed")
        self.summary_label.setText(
            f"<b>{html.escape(os.path.basename(self.dataset_path))}</b> · "
            f"{len(self.transactions):,} transactions · {len(unique_items):,} unique items<br>"
            f"Found <b>{frequent_count:,} frequent itemsets</b> and "
            f"<b>{len(self.strong_rules):,} strong rules</b><br>"
            f"Support ≥ {min_support:g} · Confidence ≥ {min_confidence:g}"
        )
        self.summary_breakdown_label.setText(
            "&nbsp;&nbsp;·&nbsp;&nbsp;".join(level_counts)
            if level_counts
            else "No frequent itemsets met these thresholds."
        )
        self.summary_top_items_label.setText(top_content)

    @staticmethod
    def _calculate_rule_lifts(strong_rules, frequent_items):
        lifts = {}
        for antecedent, consequent, confidence in strong_rules:
            consequent_support = frequent_items[len(consequent)][consequent]
            lifts[(antecedent, consequent)] = confidence / consequent_support
        return lifts

    def _populate_results(self):
        itemset_rows = []
        for level_number, level in sorted(self.frequent_items.items()):
            for itemset, support in sorted(
                level.items(), key=lambda entry: sorted(entry[0])
            ):
                itemset_rows.append(
                    (level_number, ", ".join(sorted(itemset)), f"{support:.4f}")
                )
        self._set_rows(self.itemsets_table, itemset_rows)

        rule_rows = []
        for antecedent, consequent, confidence in self.strong_rules:
            lift = self.rule_lifts[(antecedent, consequent)]
            rule_rows.append(
                (
                    ", ".join(sorted(antecedent)),
                    ", ".join(sorted(consequent)),
                    f"{confidence:.4f}",
                    f"{lift:.4f}",
                )
            )
        self._set_rows(self.rules_table, rule_rows)
        self._draw_charts()

    @staticmethod
    def _set_rows(table, rows):
        table.setRowCount(len(rows))
        for row_index, values in enumerate(rows):
            for column_index, value in enumerate(values):
                table.setItem(row_index, column_index, QTableWidgetItem(str(value)))
        table.resizeColumnsToContents()

    def _draw_charts(self):
        support_axes = self.support_canvas.axes
        support_axes.clear()
        itemsets = [
            (", ".join(sorted(itemset)), support)
            for level in self.frequent_items.values()
            for itemset, support in level.items()
        ]
        itemsets = sorted(itemsets, key=lambda entry: entry[1], reverse=True)[:12]
        if itemsets:
            labels, supports = zip(*itemsets)
            bars = support_axes.barh(
                list(reversed(labels)),
                list(reversed(supports)),
                color="#3f72d8",
                height=0.68,
            )
            for bar, value in zip(bars, reversed(supports)):
                support_axes.annotate(
                    f"{value:.3f}",
                    (bar.get_width(), bar.get_y() + bar.get_height() / 2),
                    xytext=(4, 0),
                    textcoords="offset points",
                    va="center",
                    fontsize=8,
                    color="#45546d",
                )
            support_axes.set_title("Frequent itemset support · top 12", loc="left", pad=10)
            support_axes.set_xlabel("Support")
            support_axes.set_xlim(left=0)
            support_axes.grid(axis="x", color="#e8edf5", linewidth=0.8)
            support_axes.set_axisbelow(True)
            for spine in ("top", "right", "left"):
                support_axes.spines[spine].set_visible(False)
            support_axes.tick_params(axis="y", length=0, labelsize=8)
            support_axes.tick_params(axis="x", colors="#65738b", labelsize=8)
        else:
            support_axes.text(
                0.5, 0.5, "No frequent itemsets", ha="center", va="center"
            )
            support_axes.set_axis_off()
        self.support_canvas.figure.canvas.draw_idle()

        lift_axes = self.lift_canvas.axes
        lift_axes.clear()
        rules = sorted(
            self.rule_lifts.items(), key=lambda entry: entry[1], reverse=True
        )[:12]
        if rules:
            labels = [
                f"{', '.join(sorted(rule[0]))} → {', '.join(sorted(rule[1]))}"
                for rule, _ in rules
            ]
            lifts = [lift for _, lift in rules]
            bars = lift_axes.barh(
                list(reversed(labels)),
                list(reversed(lifts)),
                color="#20a58a",
                height=0.68,
            )
            for bar, value in zip(bars, reversed(lifts)):
                lift_axes.annotate(
                    f"{value:.3f}",
                    (bar.get_width(), bar.get_y() + bar.get_height() / 2),
                    xytext=(4, 0),
                    textcoords="offset points",
                    va="center",
                    fontsize=8,
                    color="#45546d",
                )
            lift_axes.set_title("Strong rule lift · top 12", loc="left", pad=10)
            lift_axes.set_xlabel("Lift")
            lift_axes.set_xlim(left=0)
            lift_axes.grid(axis="x", color="#e8edf5", linewidth=0.8)
            lift_axes.set_axisbelow(True)
            for spine in ("top", "right", "left"):
                lift_axes.spines[spine].set_visible(False)
            lift_axes.tick_params(axis="y", length=0, labelsize=8)
            lift_axes.tick_params(axis="x", colors="#65738b", labelsize=8)
        else:
            lift_axes.text(0.5, 0.5, "No strong rules", ha="center", va="center")
            lift_axes.set_axis_off()
        self.lift_canvas.figure.canvas.draw_idle()

    def _clear_results(self):
        self._set_rows(self.itemsets_table, [])
        self._set_rows(self.rules_table, [])
        self.frequent_items = {}
        self.view_results_button.setEnabled(False)
        self.association_rules = []
        self.strong_rules = []
        self.rule_lifts = {}
        self.analysis_completed = False
        for canvas in (self.support_canvas, self.lift_canvas):
            canvas.axes.clear()
            canvas.axes.text(
                0.5,
                0.5,
                "Run an analysis to view results",
                ha="center",
                va="center",
            )
            canvas.axes.set_axis_off()
            canvas.figure.canvas.draw_idle()
        self.console.clear()
        self.summary_eyebrow.setText("READY WHEN YOU ARE")
        self.summary_headline.setText("Upload a dataset to begin")
        self.summary_label.setText(
            "After analysis, this space will summarize your transactions, "
            "unique items, frequent patterns, and rules."
        )
        self.summary_breakdown_label.setText("Run an analysis to see the breakdown.")
        self.summary_top_items_label.setText(
            "Your most frequent items will appear here after analysis."
        )

    def _refresh_dashboard(self):
        self.dataset_stat.value_label.setText(
            os.path.basename(self.dataset_path)
            if self.dataset_path
            else "No dataset loaded"
        )
        self.transaction_stat.value_label.setText(f"{len(self.transactions):,}")
        unique_items = set().union(*self.transactions) if self.transactions else set()
        self.unique_item_stat.value_label.setText(f"{len(unique_items):,}")
        itemset_count = sum(len(level) for level in self.frequent_items.values())
        self.itemset_stat.value_label.setText(
            f"{itemset_count:,}" if self.analysis_completed else "—"
        )
        self.rule_stat.value_label.setText(
            f"{len(self.strong_rules):,}" if self.analysis_completed else "—"
        )
r

def main():
    application = QApplication(sys.argv)
    window = AnalysisWindow()
    window.show()
    return application.exec()


if __name__ == "__main__":
    raise SystemExit(main())
