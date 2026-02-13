package com.sas.cqm.query;

import java.util.ArrayList;
import java.util.Map;
import java.util.concurrent.atomic.AtomicBoolean;

import com.sas.cqm.query.attr.MetricAttr;
import com.sas.cqm.query.attr.NameAttr;
import com.sas.cqm.query.attr.RunAttr;

//===========================================================================
//===========================================================================
public class MetricQuery extends AbstractQuery implements Query {
	private NameAttr nameAttr = new NameAttr(this);
	private RunAttr runAttr = new RunAttr(this);
	private MetricAttr metricAttr = new MetricAttr(this);

	//===========================================================================
	//===========================================================================
	public MetricQuery() {
		super("test_run");
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getSelect() {
		ArrayList<String> requestColumns = new ArrayList<>();
		nameAttr.getSelect(requestColumns);
		runAttr.getSelect(requestColumns);
		metricAttr.getSelect(requestColumns);
		
		return super.getSelect(requestColumns);
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getGroup(String schema) {

		ArrayList<String> requestColumns = new ArrayList<>();
		nameAttr.getGroup(requestColumns);
		runAttr.getGroup(requestColumns);
		metricAttr.getGroup(requestColumns);
		
		return super.getGroup(requestColumns);
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getOrder(String schema) {

		ArrayList<String> requestColumns = new ArrayList<>();
		nameAttr.getOrder(requestColumns);
		runAttr.getOrder(requestColumns);
		metricAttr.getOrder(requestColumns);
		
		return super.getOrder(requestColumns);
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getFrom(String schema) {
		return getFrom(schema,null);
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getFrom(String schema, String alias) {
		String f = super.getFrom(schema, alias);
		
		f += nameAttr.getFrom(schema, alias);
		f += runAttr.getFrom(schema, alias);
		f += metricAttr.getFrom(schema, alias);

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
//		}

		return f;
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getWhere(String schema) {
		String w = super.getWhere(schema);
		AtomicBoolean first = new AtomicBoolean(true);
		
		String where = nameAttr.getWhere(schema, first);
		where += runAttr.getWhere(schema, first);
		where += metricAttr.getWhere(schema, first);

//		where+=addFI("main","metric_id","metric_base","metric_nm",metricName, first);

		//where+=addF("test_metric","custom_test_metric_attr_json_doc",customAttributeMap, first);


//		where+=addF("test_metric","test_class_nm", className);
//		where+=addF("test_metric","test_type_cd", testTypeCode);
//		where+=addF("test_metric","test_description", testDesc);
//		//where+=addF("test_unit_nm",testUnitName);
//		where+=addF("test_metric","user_id", userId);
//		where+=addF("test_metric","support_email", email);
//		where+=addF("test_metric","dept", dept);
//		where+=addF("test_metric","metric_val", metricValue);
//		where+=addF("test_metric","iteration_no", iterationNum);
//		where+=addF("test_metric","segment_id", segmentId);
//		where+=addF("test_metric","metric_priority_cd", metricPriorityCode);
//
//		where+=addF("test_metric","test_container_nm", testContainerName);
//		where+=addF("test_metric","tested_product_nm", testedProductName);
//		where+=addF("test_metric","product_platform_cd", productPlatformCode);
//		where+=addF("test_metric","product_package_cd", productPackageCode);
//		where+=addF("test_metric","promotion_stage_cd", promotionStageCode);
		
		if ( w != null && w.trim().length() > 0 ) {
			where += " AND " + w ;
		}
		
		return where;
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String toString() {
		return "Metric Query Properties\n========================"
				+nameAttr
				+runAttr
				+ "\n";
	}
	
	//===========================================================================
	// NameAttr
	//===========================================================================
	public void setClassName(String className) { nameAttr.setClassName(className); }
	public void setShowMetricList(boolean value) { nameAttr.setShowMetricList(value); }
	public void setTestRunName(String testRunName) { nameAttr.setTestRunName(testRunName); }
	public void setTestName(String testName) { nameAttr.setTestName(testName); }
	public void setTestLevelPath(String testLevelPath) { nameAttr.setTestLevelPath(testLevelPath); }

	//===========================================================================
	// RunAttr
	//===========================================================================
	public void setTestUnitName(String testUnitName) { runAttr.setTestUnitName(testUnitName); }
	public void setCustomRunAttr(Map<String, String> map) { runAttr.setCustomRunAttr(map); }
	public void setTestTypeCode(String testTypeCode) { runAttr.setTestTypeCode(testTypeCode); }
	public void setTestDesc(String testDesc) { runAttr.setTestDesc(testDesc); }
	public void setTestContainerName(String testContainerName) { runAttr.setTestContainerName(testContainerName); }
	public void setTestedProductName(String testedProductName) { runAttr.setTestedProductName(testedProductName); }
	public void setUserId(String userId) { runAttr.setUserId(userId); }
	public void setEmail(String email) { runAttr.setEmail(email); }
	public void setDept(String dept) { runAttr.setDept(dept); }
	public void setProductPlatformCode(String productPlatformCode) { runAttr.setProductPlatformCode(productPlatformCode); }
	public void setProductPackageCode(String productPackageCode) { runAttr.setProductPackageCode(productPackageCode); }
	public void setPromotionStageCode(String promotionStageCode) { runAttr.setPromotionStageCode(promotionStageCode); }


	//===========================================================================
	// MetricAttr
	//===========================================================================
	public void setMetricName(String metricName) { metricAttr.setMetricName(metricName); } 
	public void setMetricValue(String metricValue) { metricAttr.setMetricValue(metricValue); } 
	public void setIterationNum(String iterationNum) { metricAttr.setIterationNum(iterationNum); } 
	public void setSegmentId(String segmentId) { metricAttr.setSegmentId(segmentId); } 
	public void setMetricPriorityCode(String metricPriorityCode) { metricAttr.setMetricPriorityCode(metricPriorityCode); } 
	public void setCustomMetricAttr(Map<String, String> map) { metricAttr.setCustomMetricAttr(map); }

}
