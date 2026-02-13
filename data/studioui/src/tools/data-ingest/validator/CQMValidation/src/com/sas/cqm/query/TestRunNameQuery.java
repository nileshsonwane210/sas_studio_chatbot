package com.sas.cqm.query;

import java.util.ArrayList;
import java.util.Map;
import java.util.concurrent.atomic.AtomicBoolean;

import com.sas.cqm.query.attr.NameAttr;
import com.sas.cqm.query.attr.RunAttr;

//===========================================================================
//===========================================================================
public class TestRunNameQuery extends AbstractQuery implements Query {
	
	private NameAttr nameAttr = new NameAttr(this);
	private RunAttr runAttr = new RunAttr(this);

	//===========================================================================
	//===========================================================================
	public TestRunNameQuery() {
		super("test_run");
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getSelect() {
		ArrayList<String> requestColumns = new ArrayList<>();
		nameAttr.getSelect(requestColumns);
		runAttr.getSelect(requestColumns);
		
		return super.getSelect(requestColumns);
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getGroup(String schema) {

		ArrayList<String> requestColumns = new ArrayList<>();
		nameAttr.getGroup(requestColumns);
		runAttr.getGroup(requestColumns);
		
		return super.getGroup(requestColumns);
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getOrder(String schema) {

		ArrayList<String> requestColumns = new ArrayList<>();
		nameAttr.getOrder(requestColumns);
		runAttr.getOrder(requestColumns);
		
		return super.getOrder(requestColumns);
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getFrom(String schema) {
		return super.getFrom(schema);
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getFrom(String schema, String alias) {
		String f = super.getFrom(schema, alias);
		
		f += nameAttr.getFrom(schema,alias);
		f += runAttr.getFrom(schema,alias);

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

		if ( w != null && w.trim().length() > 0 ) {
			where += " AND " + w ;
		}
		return where;
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String toString() {
		return "TestRunName Query Properties\n========================"
				+nameAttr
				+runAttr
				+ "\n";
	}
	
	//===========================================================================
	// NameAttr
	//===========================================================================
	public void setClassName(String className) { nameAttr.setClassName(className); }
	public void setShowMetricList(boolean value) { nameAttr.setShowMetricList(value); }
	public void setShowLevelList(boolean value) { nameAttr.setShowLevelList(value); }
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

	
}
