package com.sas.cqm.query.attr;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.atomic.AtomicBoolean;

import com.sas.cqm.query.AbstractQuery;

public class RunAttr {
	

	public static final String TEST_ID 		 = "test_run.test_id";
	public static final String TEST_NAME 	 = "test_run.test_nm";
	public static final String TEST_RUN_ID 	 = "test_run.test_run_id";
	public static final String TEST_RUN_NAME = "test_run.test_run_nm";
	public static final String CUSTOM_ATTR   = "test_run.custom_test_run_attr_json_doc";
	public static final String TEST_LEVEL	 = "test_level.test_level_path_txt";
	public static final String TEST_CLASS	 = "test_metric.test_class_nm";
	public static final String METRIC_NAME 	 = "metric_base.metric_nm";
	
	//-------------------------------------------------------
	// 
	//-------------------------------------------------------

	public Map<String,String> customAttributeMap = new HashMap<>();
	public String testUnitName;	// I don't know what this is
	
	//-------------------------------------------------------
	// ways you can filter a test_run query using test_run table attributes
	//-------------------------------------------------------
	public String testTypeCode;
	public String testDesc;
	public String testContainerName;
	public String testedProductName;
	public String userId;
	public String email;
	public String dept;
	public String productPlatformCode;
	public String productPackageCode;
	public String promotionStageCode;

	//-------------------------------------------------------
	// additional fields that could be filtered on
	//-------------------------------------------------------
//	public String testPriorityCode;
//	public String testResultURL;
//	public String testResultCode;
//	public String duName;
//	public String duVersion;
//	public String testedProductVersion;
//	public String testedProductTypeCode;
//	public String projectName;
//	public String projectVersionId;
//	public String shipEvent;
//	public String releaseEvent;			// must scan list
//	public int employeeId;

	private AbstractQuery query;

	//===========================================================================
	//===========================================================================
	public RunAttr(AbstractQuery q) {
		query = q;
	}

	//===========================================================================
	//===========================================================================
	public void addAllColumn(ArrayList<String> requestColumns) {

		requestColumns.add("test_run.test_type_cd");
		requestColumns.add("test_run.test_desc");
		requestColumns.add("test_run.test_result_url_txt");
		requestColumns.add("test_run.test_result_cd");
		requestColumns.add("test_run.test_container_id");
		requestColumns.add("test_run.test_container_nm");
		requestColumns.add("test_run.test_run_start_dttm");
		requestColumns.add("test_run.test_run_end_dttm");
		requestColumns.add("test_run.du_id");
		requestColumns.add("test_run.du_version_id");
		requestColumns.add("test_run.product_id");
		requestColumns.add("test_run.product_version_id");
		requestColumns.add("test_run.tested_product_nm");
		requestColumns.add("test_run.tested_product_version_no");
		requestColumns.add("test_run.tested_product_type_cd");
		requestColumns.add("test_run.project_id");
		requestColumns.add("test_run.ship_event_nm");
		requestColumns.add("test_run.employee_id");
		requestColumns.add("test_run.user_id");
		requestColumns.add("test_run.support_email_id");
		requestColumns.add("test_run.test_department_nm");
		requestColumns.add("test_run.product_platform_cd");
		requestColumns.add("test_run.product_package_cd");
		requestColumns.add("test_run.promotion_stage_cd");
		requestColumns.add("test_run.test_priority_cd");
		requestColumns.add("test_run.test_segment_type_cd");
		//
		requestColumns.add("CAST(test_run.project_json_doc AS TEXT)");
		requestColumns.add("CAST(test_run.release_event_json_doc AS TEXT)");
		requestColumns.add("CAST(test_run.hw_infrastructure_json_doc AS TEXT)");
		requestColumns.add("CAST(test_run.custom_test_run_attr_json_doc AS TEXT)");
	}

	//===========================================================================
	//===========================================================================
	public void conditionalGetColumns(ArrayList<String> requestColumns ) {
		
		boolean showCustom = ( customAttributeMap != null && customAttributeMap.size() > 0 );
		if ( showCustom ) { requestColumns.add(CUSTOM_ATTR); }	// not sure how this will play with CONCAT_WS

		// default - always show these
		requestColumns.add(TEST_RUN_NAME); 
		requestColumns.add(TEST_RUN_ID);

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
	// RunAttr only adds support for custom run metrics above nameAttr
	//===========================================================================
	public String getFrom(String schema, String alias) {
		String f = "";

		// Need only additions if not covered by NameAttr getFrom, since now based on same structure

		return f;
	}

	//===========================================================================
	//===========================================================================
	public String getWhere(String schema, AtomicBoolean first) {
		String where = "";

		// Need only additions if not covered by NameAttr getFrom, since now based on same structure

		// the only supported filter at the moment is custom attr at the run level
		where+=query.addF("test_run","custom_test_run_attr_json_doc", customAttributeMap, first, "RunAttr");
		
		return where;
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String toString() {
		return "TestRunName Query Properties\n========================"
				+AbstractQuery.add("testTypeCode",testTypeCode)
				+AbstractQuery.add("testDesc",testDesc)
				+AbstractQuery.add("userId",userId)
				+AbstractQuery.add("email",email)
				+AbstractQuery.add("dept",dept)
				+AbstractQuery.add("customAttribute",customAttributeMap)
				+AbstractQuery.add("containerName",testContainerName)
				+AbstractQuery.add("testedProductName",testedProductName)
				+AbstractQuery.add("platformCode",productPlatformCode)
				+AbstractQuery.add("packageCode",productPackageCode)
				+AbstractQuery.add("promotionStageCode",promotionStageCode)
				+ "\n";
				//+AbstractQuery.add("testUnitName",testUnitName)
	}

	//===========================================================================
	// Generated setter/getter below this point
	//===========================================================================
	public String getTestUnitName() { return testUnitName; }
	public String getTestTypeCode() { return testTypeCode; }
	public String getTestDesc() { return testDesc; }
	public String getTestContainerName() { return testContainerName; }
	public String getTestedProductName() { return testedProductName; }
	public String getUserId() { return userId; }
	public String getEmail() { return email; } 
	public String getDept() { return dept; } 
	public String getProductPlatformCode() { return productPlatformCode; } 
	public String getProductPackageCode() { return productPackageCode; }
	public String getPromotionStageCode() { return promotionStageCode; }
	public Map<String,String> getCustomRunAttr() { return customAttributeMap; } 

	public void setTestUnitName(String testUnitName) { this.testUnitName = testUnitName; } 
	public void setTestTypeCode(String testTypeCode) { this.testTypeCode = testTypeCode; } 
	public void setTestDesc(String testDesc) { this.testDesc = testDesc; }
	public void setTestContainerName(String testContainerName) { this.testContainerName = testContainerName; }
	public void setTestedProductName(String testedProductName) { this.testedProductName = testedProductName; }
	public void setUserId(String userId) { this.userId = userId; }
	public void setEmail(String email) { this.email = email; } 
	public void setDept(String dept) { this.dept = dept; } 
	public void setProductPlatformCode(String productPlatformCode) { this.productPlatformCode = productPlatformCode; } 
	public void setProductPackageCode(String productPackageCode) { this.productPackageCode = productPackageCode; }
	public void setPromotionStageCode(String promotionStageCode) { this.promotionStageCode = promotionStageCode; }
	public void setCustomRunAttr(Map<String,String> map) { this.customAttributeMap.clear(); this.customAttributeMap.putAll(map); }

	
}
