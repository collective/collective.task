from collective.task.behaviors import ITask
from collective.task.testing import COLLECTIVE_TASK_FUNCTIONAL_TESTING
from plone import api
from plone.app.testing import login
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID
from plone.app.testing import TEST_USER_NAME
from zope.component import getMultiAdapter

import unittest


class TestTaskItemView(unittest.TestCase):

    layer = COLLECTIVE_TASK_FUNCTIONAL_TESTING

    def setUp(self):
        super().setUp()
        self.portal = self.layer["portal"]
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        login(self.portal, TEST_USER_NAME)
        self.task = api.content.create(
            container=self.portal, type="task", id="task", title="Task"
        )

    def assigned_user_help(self):
        view = getMultiAdapter((self.task, self.task.REQUEST), name="item_view")
        view.updateFieldsFromSchemata()
        view.updateWidgets()
        return view.widgets["ITask.assigned_user"].field.description

    def test_updateWidgets(self):
        self.assertEqual(self.assigned_user_help(), "")
        # a task to assign without assigned user asks for one, on a copy of the field
        api.content.transition(obj=self.task, transition="do_to_assign")
        self.assertEqual(
            self.assigned_user_help(),
            "You must select an assigned user before continuing !",
        )
        self.assertEqual(ITask["assigned_user"].description, "")
        self.task.assigned_user = TEST_USER_NAME
        self.assertEqual(self.assigned_user_help(), "")
