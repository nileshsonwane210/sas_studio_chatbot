package com.sas.cqm.query.attr;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.atomic.AtomicBoolean;

import com.sas.cqm.query.AbstractQuery;

public class MetricAttr {
	public static final String CUSTOM_ATTR   = "test_metric.custom_test_metric_attr_json_doc";
	public static final String METRIC_NAME   = "metric_base.metric_nm";
	public static final String METRIC_VALUE  = "test_metric.test_metric_val";
	public static final String ITERATION_NUM = "test_metric.test_metric_iteration_no";
	public static final String SEGMENT_ID    = "test_metric.test_segment_id";
	public static final String PRIORITY_CODE = "test_metric.test_priority_cd";
	public static final String TEST_CLASS	 = "test_metric.test_class_nm";

	//-------------------------------------------------------
	// 
	//-------------------------------------------------------
	// ways you can filter a metric query using metric_base table attributes
	private String metricName;

	// ways you can filter a metric query using test_metric table attributes
	private String metricValue;
	private String iterationNum;
	private String segmentId;		// <== segmentId is the mechansim to record vuserId; 
	private String metricPriorityCode;

	public Map<String,String> customAttributeMap = new HashMap<>();
	
	//-------------------------------------------------------
	// ways you can filter a metric query using test_metric table attributes
	//-------------------------------------------------------

	private AbstractQuery query;

	//===========================================================================
	//===========================================================================
	public MetricAttr(AbstractQuery q) {
		query = q;
	}

	//===========================================================================
	//===========================================================================
	public void addAllColumn(ArrayList<String> requestColumns) {

		requestColumns.add(ITERATION_NUM);
		requestColumns.add(SEGMENT_ID);
		requestColumns.add(PRIORITY_CODE);
		//
		requestColumns.add("CAST(test_metric.custom_test_metric_attr_json_doc AS TEXT)");
	}

	//===========================================================================
	//===========================================================================
	public void conditionalGetColumns(ArrayList<String> requestColumns ) {
		
		boolean showCustom = ( customAttributeMap != null && customAttributeMap.size() > 0 );
		if ( showCustom ) { requestColumns.add(CUSTOM_ATTR); }	// not sure how this will play with CONCAT_WS

		// default - always show these
		requestColumns.add(TEST_CLASS);
		requestColumns.add(METRIC_NAME); 
		requestColumns.add(METRIC_VALUE);

		addAllColumn(requestColumns);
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

		// only needs to add  to nameAttr & runAttr getFrom()
//		String baseTable = "test_metric";
//
//		// can't use nameAttr or runAttr.getFrom(), because Join structure is different
//
//		f += "\n\tLEFT JOIN "+schema+".test_run ON test_metric.test_run_id = test_run.test_run_id"; 
//		f += "\n\tLEFT JOIN "+schema+".test_base ON test_base.test_id = test_run.test_id"; 
//
//		//if ( testLevelPath != null && testLevelPath.trim().length() > 0 ) {
//			f += "\n\tLEFT JOIN "+schema+".test_level ON "+baseTable+".test_level_id = test_level.test_level_id";
//		//}
//
//		//if ( metricName != null && metricName.trim().length() > 0 ) {
//			f += "\n\tLEFT JOIN main.metric_base ON "+baseTable+".metric_id = metric_base.metric_id";
//		//}

		return f;
	}

	//===========================================================================
	//===========================================================================
	public String getWhere(String schema, AtomicBoolean first) {
		String where = "";

		// the only supported filter at the moment is custom attr at the run level
		where+=query.addF("test_metric","custom_test_metric_attr_json_doc", customAttributeMap, first, "MetricAttr");

		if ( metricName != null && metricName.trim().length() > 0 ) {
			where += query.addF("metric_base","metric_nm", metricName, first, "Metric Attr");
		}
		
		return where;
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String toString() {
		return "TestRunName Query Properties\n========================"
				+AbstractQuery.add("metricName",metricName)
				+AbstractQuery.add("metricValue",metricValue)
				+AbstractQuery.add("iterationNum",iterationNum)
				+AbstractQuery.add("segmentId",segmentId)
				+AbstractQuery.add("metricPriorityCode",metricPriorityCode)
				+AbstractQuery.add("customMetricAttribute",customAttributeMap)
				+ "\n";
				//+AbstractQuery.add("testUnitName",testUnitName)
	}

	//===========================================================================
	// Generated setter/getter below this point
	//===========================================================================
	public String getMetricName() { return metricName; } 
	public String getMetricValue() { return metricValue; } 
	public String getIterationNum() { return iterationNum; } 
	public String getSegmentId() { return segmentId; } 
	public String getMetricPriorityCode() { return metricPriorityCode; } 
	public Map<String,String> getCustomMetricAttr() { return customAttributeMap; } 

	public void setMetricName(String metricName) { this.metricName = metricName; }
	public void setMetricValue(String metricValue) { this.metricValue = metricValue; }
	public void setIterationNum(String iterationNum) { this.iterationNum = iterationNum; }
	public void setSegmentId(String segmentId) { this.segmentId = segmentId; }
	public void setMetricPriorityCode(String metricPriorityCode) { this.metricPriorityCode = metricPriorityCode; }
	public void setCustomMetricAttr(Map<String,String> map) { this.customAttributeMap.clear(); this.customAttributeMap.putAll(map); }


	
}
