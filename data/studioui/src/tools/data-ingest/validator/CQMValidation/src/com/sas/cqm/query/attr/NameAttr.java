package com.sas.cqm.query.attr;

import java.util.ArrayList;
import java.util.concurrent.atomic.AtomicBoolean;

import com.sas.cqm.query.AbstractQuery;

public class NameAttr {
	//-------------------------------------------------------
	// reimplementation based up test_run table. Not as efficient as using test_base
	// but all Query types can share implementation this way.
	// there is no need to ever join with test_base table this way.
	//-------------------------------------------------------
	public static final String TEST_ID 		= "test_run.test_id";
	public static final String TEST_NAME 	= "test_run.test_nm";
	public static final String TEST_LEVEL	= "test_level.test_level_path_txt";
	public static final String TEST_CLASS	= "test_metric.test_class_nm";
	public static final String METRIC_NAME 	= "metric_base.metric_nm";
	
	// ways you can filter a test_name query using test_base table attributes
	public String testName;
	public String testRunName;
	public String testLevelPath;
	public boolean showMetricList;
	public boolean showLevelList;
	public String className;

	private AbstractQuery query;

	//===========================================================================
	//===========================================================================
	public NameAttr(AbstractQuery q) {
		query = q;
	}

	//===========================================================================
	//===========================================================================
	public void conditionalGetColumns(ArrayList<String> requestColumns ) {
		
		boolean showLevels = ( testLevelPath != null && testLevelPath.trim().length() > 0 );
		boolean showClass = ( className != null && className.trim().length() > 0 );
		
		if ( showMetricList ) { requestColumns.add(METRIC_NAME); }
		if ( showLevelList || showLevels ) { requestColumns.add(TEST_LEVEL);  }
		if ( showClass ) { requestColumns.add(TEST_CLASS);  }

		// default - always show these
		requestColumns.add(TEST_NAME); 
		requestColumns.add(TEST_ID);
	}

	//===========================================================================
	//===========================================================================
	public void getSelect(ArrayList<String> requestColumns ) {
		
		conditionalGetColumns(requestColumns);
	}

	//===========================================================================
	//===========================================================================
	public void getGroup(ArrayList<String> requestColumns ) {

		conditionalGetColumns(requestColumns);
	}
		
	//===========================================================================
	//===========================================================================
	public void getOrder(ArrayList<String> requestColumns ) {

		conditionalGetColumns(requestColumns);
	}

	//===========================================================================
	//===========================================================================
	public String getFrom(String schema, String alias) {
		
		String f = "";
		//boolean showClass = ( className != null && className.trim().length() > 0 );
		//boolean showLevels = showClass || showLevelList || ( testLevelPath != null && testLevelPath.trim().length() > 0 );
		//boolean showMetrics = ( showMetricList || showLevels ) ;

		f += "\n\tLEFT JOIN "+schema+".test_metric ON test_run.test_run_id = test_metric.test_run_id";
		f += "\n\tLEFT JOIN       main.metric_base ON test_metric.metric_id = metric_base.metric_id";
		f += "\n\tLEFT JOIN "+schema+".test_level ON test_metric.test_level_id = test_level.test_level_id";
		return f;
	}

	//===========================================================================
	//===========================================================================
	public String getWhere(String schema, AtomicBoolean first) {

		String where = "";

		if ( (testRunName == null || testRunName.trim().length() == 0 ) 
				&& (testName == null  || testName.trim().length()    == 0) ) {
			throw new RuntimeException("Neither test_nm nor test_run_nm filter was given");
		}

		if ( testRunName != null && testRunName.trim().length() > 0 ) {
			where += query.addF("test_run","test_run_nm",testRunName,first,"NameAttr");
		}

		if ( testName != null && testName.trim().length() > 0 ) {
			where += query.addF("test_run","test_nm",testName,first,"NameAttr");
		}

		where += query.addF("test_level","test_level_path_txt",testLevelPath,first,"NameAttr");
		where += query.addF("test_metric","test_class_nm",className,first,"NameAttr");

		return where;
	}
	
	//===========================================================================
	// Generated setter/getter below this point
	//===========================================================================

	public String getClassName() { return className; }
	public boolean getShowMetricList() { return showMetricList; } 
	public boolean getShowLevelList() { return showLevelList; } 
	public String getTestRunName() { return testRunName; }
	public String getTestName() { return testName; }
	public String getTestLevelPath() { return testLevelPath; }

	public void setClassName(String className) { this.className = className; }
	public void setShowMetricList(boolean value) { this.showMetricList = value; } 
	public void setShowLevelList(boolean value) { this.showLevelList = value; } 
	public void setTestRunName(String testRunName) { this.testRunName = testRunName; }
	public void setTestName(String testName) { this.testName = testName; }
	public void setTestLevelPath(String testLevelPath) { this.testLevelPath = testLevelPath; }

	//===========================================================================
	//===========================================================================
	@Override
	public String toString() {
		return "TestName Query Properties\n========================"
				+AbstractQuery.add("testName",testName)
				+AbstractQuery.add("testRunName",testRunName)
				+AbstractQuery.add("testLevelPath",testLevelPath)
				+AbstractQuery.add("className",className)
				+AbstractQuery.add("showMetricList",Boolean.toString(showMetricList))
				+AbstractQuery.add("showLevelList",Boolean.toString(showLevelList))
				+ "\n";
	}
	
}
