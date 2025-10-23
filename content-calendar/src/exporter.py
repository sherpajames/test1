"""
Content Calendar Exporter

Exports content calendars to various formats: CSV, JSON, and Airtable-compatible.
"""

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
import pandas as pd


class CalendarExporter:
    """
    Exports content calendars to multiple formats.
    """

    def __init__(self, output_dir: Optional[str] = None):
        """
        Initialize the exporter.

        Args:
            output_dir: Directory to save exported files
        """
        if output_dir is None:
            output_dir = Path(__file__).parent.parent / "output" / "calendars"
        else:
            output_dir = Path(output_dir)

        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_to_csv(
        self,
        calendar_data: Dict,
        filename: str,
        include_metadata: bool = True
    ) -> str:
        """
        Export calendar to CSV format.

        Args:
            calendar_data: Calendar dictionary with topics and metadata
            filename: Output filename (without extension)
            include_metadata: Include metadata rows at top

        Returns:
            Path to exported CSV file
        """
        filepath = self.output_dir / f"{filename}.csv"

        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            # Write metadata if requested
            if include_metadata:
                writer = csv.writer(csvfile)
                writer.writerow(['Calendar Metadata'])
                writer.writerow(['Client', calendar_data.get('client_name', 'N/A')])
                writer.writerow(['Industry', calendar_data.get('industry', 'N/A')])
                writer.writerow(['Generated', calendar_data.get('generated_date', 'N/A')])
                writer.writerow(['Duration', f"{calendar_data.get('duration_days', 'N/A')} days"])
                writer.writerow([])  # Empty row

            # Write topic data
            topics = calendar_data.get('topics', [])

            if topics:
                # Define columns
                fieldnames = [
                    'Date',
                    'Title',
                    'Category',
                    'Priority',
                    'Hook',
                    'Keywords',
                    'Target Audience',
                    'Funnel Stage',
                    'Description',
                    'Status'
                ]

                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

                for topic in topics:
                    # Handle both dict and object formats
                    if hasattr(topic, '__dict__'):
                        topic_dict = topic.__dict__
                    else:
                        topic_dict = topic

                    row = {
                        'Date': topic_dict.get('scheduled_date', ''),
                        'Title': topic_dict.get('title', ''),
                        'Category': topic_dict.get('category', ''),
                        'Priority': topic_dict.get('priority', ''),
                        'Hook': topic_dict.get('hook', ''),
                        'Keywords': ', '.join(topic_dict.get('keywords', [])) if isinstance(topic_dict.get('keywords'), list) else topic_dict.get('keywords', ''),
                        'Target Audience': topic_dict.get('target_audience', ''),
                        'Funnel Stage': topic_dict.get('funnel_stage', ''),
                        'Description': topic_dict.get('description', ''),
                        'Status': topic_dict.get('status', 'Pending')
                    }
                    writer.writerow(row)

        return str(filepath)

    def export_to_json(
        self,
        calendar_data: Dict,
        filename: str,
        pretty: bool = True
    ) -> str:
        """
        Export calendar to JSON format.

        Args:
            calendar_data: Calendar dictionary with topics and metadata
            filename: Output filename (without extension)
            pretty: Pretty-print JSON with indentation

        Returns:
            Path to exported JSON file
        """
        filepath = self.output_dir / f"{filename}.json"

        # Convert any objects to dicts
        export_data = self._prepare_for_json(calendar_data)

        with open(filepath, 'w', encoding='utf-8') as jsonfile:
            if pretty:
                json.dump(export_data, jsonfile, indent=2, default=str)
            else:
                json.dump(export_data, jsonfile, default=str)

        return str(filepath)

    def export_to_airtable_json(
        self,
        calendar_data: Dict,
        filename: str
    ) -> str:
        """
        Export calendar in Airtable-compatible JSON format.

        Args:
            calendar_data: Calendar dictionary with topics and metadata
            filename: Output filename (without extension)

        Returns:
            Path to exported JSON file
        """
        filepath = self.output_dir / f"{filename}_airtable.json"

        topics = calendar_data.get('topics', [])

        # Format for Airtable import
        airtable_records = []

        for topic in topics:
            if hasattr(topic, '__dict__'):
                topic_dict = topic.__dict__
            else:
                topic_dict = topic

            record = {
                "fields": {
                    "Title": topic_dict.get('title', ''),
                    "Scheduled Date": topic_dict.get('scheduled_date', ''),
                    "Category": topic_dict.get('category', ''),
                    "Priority": topic_dict.get('priority', ''),
                    "Hook": topic_dict.get('hook', ''),
                    "Keywords": ', '.join(topic_dict.get('keywords', [])) if isinstance(topic_dict.get('keywords'), list) else topic_dict.get('keywords', ''),
                    "Target Audience": topic_dict.get('target_audience', ''),
                    "Funnel Stage": topic_dict.get('funnel_stage', ''),
                    "Description": topic_dict.get('description', ''),
                    "Status": topic_dict.get('status', 'Pending'),
                    "Client": calendar_data.get('client_name', ''),
                    "Industry": calendar_data.get('industry', '')
                }
            }
            airtable_records.append(record)

        export_data = {
            "records": airtable_records
        }

        with open(filepath, 'w', encoding='utf-8') as jsonfile:
            json.dump(export_data, jsonfile, indent=2, default=str)

        return str(filepath)

    def export_to_excel(
        self,
        calendar_data: Dict,
        filename: str
    ) -> str:
        """
        Export calendar to Excel format with multiple sheets.

        Args:
            calendar_data: Calendar dictionary with topics and metadata
            filename: Output filename (without extension)

        Returns:
            Path to exported Excel file
        """
        filepath = self.output_dir / f"{filename}.xlsx"

        # Create Excel writer
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            # Sheet 1: Calendar metadata
            metadata_df = pd.DataFrame({
                'Property': ['Client', 'Industry', 'Generated Date', 'Duration (days)', 'Total Topics'],
                'Value': [
                    calendar_data.get('client_name', 'N/A'),
                    calendar_data.get('industry', 'N/A'),
                    calendar_data.get('generated_date', 'N/A'),
                    calendar_data.get('duration_days', 'N/A'),
                    len(calendar_data.get('topics', []))
                ]
            })
            metadata_df.to_excel(writer, sheet_name='Metadata', index=False)

            # Sheet 2: All topics
            topics = calendar_data.get('topics', [])
            if topics:
                topics_data = []
                for topic in topics:
                    if hasattr(topic, '__dict__'):
                        topic_dict = topic.__dict__
                    else:
                        topic_dict = topic

                    topics_data.append({
                        'Date': topic_dict.get('scheduled_date', ''),
                        'Title': topic_dict.get('title', ''),
                        'Category': topic_dict.get('category', ''),
                        'Priority': topic_dict.get('priority', ''),
                        'Hook': topic_dict.get('hook', ''),
                        'Keywords': ', '.join(topic_dict.get('keywords', [])) if isinstance(topic_dict.get('keywords'), list) else topic_dict.get('keywords', ''),
                        'Target Audience': topic_dict.get('target_audience', ''),
                        'Funnel Stage': topic_dict.get('funnel_stage', ''),
                        'Description': topic_dict.get('description', ''),
                        'Status': topic_dict.get('status', 'Pending')
                    })

                topics_df = pd.DataFrame(topics_data)
                topics_df.to_excel(writer, sheet_name='Content Calendar', index=False)

                # Sheet 3: Summary by category
                category_summary = topics_df.groupby('Category').size().reset_index(name='Count')
                category_summary.to_excel(writer, sheet_name='Category Summary', index=False)

                # Sheet 4: Summary by priority
                priority_summary = topics_df.groupby('Priority').size().reset_index(name='Count')
                priority_summary.to_excel(writer, sheet_name='Priority Summary', index=False)

        return str(filepath)

    def export_all_formats(
        self,
        calendar_data: Dict,
        base_filename: str
    ) -> Dict[str, str]:
        """
        Export calendar to all available formats.

        Args:
            calendar_data: Calendar dictionary with topics and metadata
            base_filename: Base filename (without extension)

        Returns:
            Dictionary mapping format names to file paths
        """
        exports = {}

        try:
            exports['csv'] = self.export_to_csv(calendar_data, base_filename)
        except Exception as e:
            print(f"Warning: CSV export failed: {str(e)}")

        try:
            exports['json'] = self.export_to_json(calendar_data, base_filename)
        except Exception as e:
            print(f"Warning: JSON export failed: {str(e)}")

        try:
            exports['airtable'] = self.export_to_airtable_json(calendar_data, base_filename)
        except Exception as e:
            print(f"Warning: Airtable JSON export failed: {str(e)}")

        try:
            exports['excel'] = self.export_to_excel(calendar_data, base_filename)
        except Exception as e:
            print(f"Warning: Excel export failed: {str(e)}")

        return exports

    def _prepare_for_json(self, data: any) -> any:
        """
        Prepare data for JSON serialization.

        Args:
            data: Data to prepare

        Returns:
            JSON-serializable version of data
        """
        if isinstance(data, dict):
            return {k: self._prepare_for_json(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self._prepare_for_json(item) for item in data]
        elif hasattr(data, '__dict__'):
            return self._prepare_for_json(data.__dict__)
        elif isinstance(data, datetime):
            return data.isoformat()
        else:
            return data

    def generate_report(
        self,
        calendar_data: Dict,
        filename: str
    ) -> str:
        """
        Generate a summary report of the content calendar.

        Args:
            calendar_data: Calendar dictionary with topics and metadata
            filename: Output filename (without extension)

        Returns:
            Path to report file
        """
        filepath = self.output_dir.parent / "reports" / f"{filename}_report.txt"
        filepath.parent.mkdir(parents=True, exist_ok=True)

        topics = calendar_data.get('topics', [])

        # Calculate statistics
        total_topics = len(topics)

        categories = {}
        priorities = {}
        funnel_stages = {}

        for topic in topics:
            if hasattr(topic, '__dict__'):
                topic_dict = topic.__dict__
            else:
                topic_dict = topic

            # Count categories
            cat = topic_dict.get('category', 'unknown')
            categories[cat] = categories.get(cat, 0) + 1

            # Count priorities
            pri = topic_dict.get('priority', 'unknown')
            priorities[pri] = priorities.get(pri, 0) + 1

            # Count funnel stages
            stage = topic_dict.get('funnel_stage', 'unknown')
            funnel_stages[stage] = funnel_stages.get(stage, 0) + 1

        # Write report
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write("CONTENT CALENDAR REPORT\n")
            f.write("=" * 60 + "\n\n")

            f.write(f"Client: {calendar_data.get('client_name', 'N/A')}\n")
            f.write(f"Industry: {calendar_data.get('industry', 'N/A')}\n")
            f.write(f"Generated: {calendar_data.get('generated_date', 'N/A')}\n")
            f.write(f"Duration: {calendar_data.get('duration_days', 'N/A')} days\n\n")

            f.write("-" * 60 + "\n")
            f.write(f"TOTAL TOPICS: {total_topics}\n")
            f.write("-" * 60 + "\n\n")

            f.write("CATEGORY DISTRIBUTION:\n")
            for cat, count in sorted(categories.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / total_topics * 100) if total_topics > 0 else 0
                f.write(f"  {cat.capitalize()}: {count} ({percentage:.1f}%)\n")

            f.write("\nPRIORITY DISTRIBUTION:\n")
            for pri, count in sorted(priorities.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / total_topics * 100) if total_topics > 0 else 0
                f.write(f"  {pri.capitalize()}: {count} ({percentage:.1f}%)\n")

            f.write("\nFUNNEL STAGE DISTRIBUTION:\n")
            for stage, count in sorted(funnel_stages.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / total_topics * 100) if total_topics > 0 else 0
                f.write(f"  {stage.capitalize()}: {count} ({percentage:.1f}%)\n")

            f.write("\n" + "=" * 60 + "\n")
            f.write("END OF REPORT\n")
            f.write("=" * 60 + "\n")

        return str(filepath)


def main():
    """Example usage"""
    from datetime import datetime

    # Sample calendar data
    sample_calendar = {
        "client_name": "ABC Heating & Cooling",
        "industry": "hvac",
        "generated_date": datetime.now().isoformat(),
        "duration_days": 90,
        "topics": [
            {
                "scheduled_date": "2025-10-27",
                "title": "5 Signs Your AC Needs Repair",
                "category": "problem-solving",
                "priority": "high",
                "hook": "Is your AC making strange noises?",
                "keywords": ["AC repair", "HVAC problems", "troubleshooting"],
                "target_audience": "homeowners",
                "funnel_stage": "awareness",
                "description": "Identify common AC problems before they become emergencies.",
                "status": "Pending"
            },
            {
                "scheduled_date": "2025-10-30",
                "title": "How to Change Your Air Filter",
                "category": "educational",
                "priority": "medium",
                "hook": "Changing your air filter is easier than you think.",
                "keywords": ["air filter", "HVAC maintenance", "DIY"],
                "target_audience": "homeowners",
                "funnel_stage": "consideration",
                "description": "Step-by-step guide to changing your HVAC air filter.",
                "status": "Pending"
            }
        ]
    }

    exporter = CalendarExporter()

    print("Exporting sample calendar...\n")

    # Export to all formats
    exports = exporter.export_all_formats(sample_calendar, "sample_calendar")

    print("Exported files:")
    for format_name, filepath in exports.items():
        print(f"  {format_name.upper()}: {filepath}")

    # Generate report
    report_path = exporter.generate_report(sample_calendar, "sample_calendar")
    print(f"\nReport: {report_path}")


if __name__ == "__main__":
    main()
