package com.sas.cqm.query;

import java.util.ArrayList;
import java.util.concurrent.atomic.AtomicBoolean;

import com.sas.cqm.query.attr.NameAttr;

//===========================================================================
//===========================================================================
public class TestNameQuery extends AbstractQuery implements Query {
	
	public NameAttr nameAttr = new NameAttr(this);

	//===========================================================================
	//===========================================================================
	public TestNameQuery() {
		super("test_run");
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getSelect() {
		ArrayList<String> requestColumns = new ArrayList<>();
		nameAttr.getSelect(requestColumns ) ;

		return super.getSelect(requestColumns);
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getGroup(String schema) {
		ArrayList<String> requestColumns = new ArrayList<>();
		nameAttr.getGroup(requestColumns ) ;

		return super.getGroup(requestColumns);
		
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getOrder(String schema) {
		ArrayList<String> requestColumns = new ArrayList<>();
		nameAttr.getOrder(requestColumns ) ;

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
		
		f+= nameAttr.getFrom(schema, alias);
		
		return f;
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getWhere(String schema) {

		String w = super.getWhere(schema);
		AtomicBoolean first = new AtomicBoolean(true);
		
		String where = nameAttr.getWhere(schema, first);

		if ( w != null && w.trim().length() > 0 ) {
			where += " AND " + w ;
		}
		return where;
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String toString() {
		return "TestName Query Properties\n========================"
				+nameAttr
				+ "\n";
	}

	//===========================================================================
	//===========================================================================
	public void setClassName(String className) { nameAttr.setClassName(className); }
	public void setShowMetricList(boolean value) { nameAttr.setShowMetricList(value); }
	public void setShowLevelList(boolean value) { nameAttr.setShowLevelList(value); }
	public void setTestRunName(String testRunName) { nameAttr.setTestRunName(testRunName); }
	public void setTestName(String testName) { nameAttr.setTestName(testName); }
	public void setTestLevelPath(String testLevelPath) { nameAttr.setTestLevelPath(testLevelPath); }

}
