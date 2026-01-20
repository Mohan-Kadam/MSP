import jpype
import mpxj
import pandas as pd
from datetime import datetime, timedelta
import sys
import json



def mpp_data(mpp_file_path):
    try:
        if not jpype.isJVMStarted():
            jpype.startJVM(r"C:\Program Files\Java\jdk-23\bin\server\jvm.dll")
            #print("JVM started successfully.")
    except Exception as e:
        pass
        #print(f"Failed to start JVM: {e}")
    
    from java.lang import Double
    from net.sf.mpxj.reader import UniversalProjectReader
    from net.sf.mpxj.writer import UniversalProjectWriter, FileFormat
    
    # Path to the MPP fil\\
    
    # Read the project file using UniversalProjectReader
    project = UniversalProjectReader().read(mpp_file_path)
    print(project)
    print("---------------------------------------")
    print(project.getTasks())
    tasks_data = []
    
    
    def parse_mixed_value(value):
        if value is None:
            return None
    
        type_str = str(type(value))
        #print("func",value, type(value))
    
        
        # LocalDateTime → Python datetime
        if 'java.time.LocalDateTime' in type_str:
            try:
                return datetime.fromisoformat(str(value))
            except ValueError:
                return value
    
        # Duration → Python timedelta
        elif 'net.sf.mpxj.Duration' in type_str:
            try:
                amount = value.getDuration()
                units = str(value.getUnits())  # DAYS, HOURS, MINUTES
                if 'DAY' in units:
                    return timedelta(days=amount)
                elif 'HOUR' in units:
                    return timedelta(hours=amount)
                elif 'MINUTE' in units:
                    return timedelta(minutes=amount)
                else:
                    return amount
            except Exception:
                return str(value)
    
        # Java Double
        elif 'java.lang.Double' in type_str:
            return float(value)
    
        # Java Integer
        elif 'java.lang.Integer' in type_str:
            return int(value)
    
        # Java enum types (AccrueType, ConstraintType, etc.)
        elif 'net.sf.mpxj.' in type_str and 'Type' in type_str:
            return str(value)
    
        # Java ArrayList
        elif 'java.util.ArrayList' in type_str:
            try:
                return list(value)
            except Exception:
                return str(value)
    
        # Python types
        elif isinstance(value, (bool, float, int, datetime)):
            return value
    
        # String fallback
        elif isinstance(value, str):
            try:
                return datetime.fromisoformat(value)
            except ValueError:
                try:
                    return float(value)
                except ValueError:
                    return value
    
        return value
    
    # Iterate through all tasks in the project
    for task in project.getTasks():
        task_info = {}
        print("Task",task)
        # Iterate over all attributes of the task
        for attribute in dir(task):
            if not attribute.startswith('__'):  # Skip special attributes
                try:
                    value = getattr(task, attribute)() if callable(getattr(task, attribute)) else getattr(task, attribute)
                    print("1",value)
                    # Remove leading underscores from attribute names
                    att = attribute[3:]
    
                    # # Convert datetime fields to string format if they are datetime objects
                    # print(value)
                    # if isinstance(value, datetime):
                    #     print(value)
                    #     value = value.strftime("%Y-%m-%d %H:%M:%S")
    
                    final_value = parse_mixed_value(value)
                    # print("for", value, type(final_value))
                    
    
                    # Store the attribute and value if the value is not None
                    if final_value is not None:
                        task_info[att] = final_value
                except Exception as e:
                    print("2")
                    continue
        break
        tasks_data.append(task_info)
        # Add the task info to the list of tasks data
    return tasks_data

if __name__ == "__main__":
    #mpp_file_path = sys.argv[1]
    mpp_file_path = r"D:\Harsh\Django\MSP Django-React Zip\backend\django Server\myproject\uploads\300924 Dharavi Schedule Final MRM test.mpp"
    tasks = mpp_data(mpp_file_path)
    #print(json.dumps(tasks, default=str))
