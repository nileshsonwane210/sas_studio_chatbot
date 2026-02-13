import xml.etree.ElementTree as ET
import platform
from datetime import datetime
import os
import xml.dom.minidom


def update_timestamp_hostname_to_xml(file_path):
    # Check if the file exists
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    # Parse the XML file
    tree = ET.parse(file_path)
    root = tree.getroot()

    # Update timestamp and hostname
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    hostname = platform.node()

    root.set('timestamp', timestamp)
    root.set('hostname', hostname)

    # Write the updated XML back to the file
    tree.write(file_path, encoding='utf-8', xml_declaration=True)

    # Format the XML for readability
    with open(file_path, 'r') as file:
        xml_content = file.read()
        xml_dom = xml.dom.minidom.parseString(xml_content)
        pretty_xml = xml_dom.toprettyxml()

    # Write the formatted XML back to the file
    with open(file_path, 'w') as file:
        file.write(pretty_xml)


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Usage: python fix_results_xml.py <path_to_results.xml>")
        sys.exit(1)

    update_timestamp_hostname_to_xml(sys.argv[1])
