"""Setup/installation tests for this package."""

from collective.task.interfaces import ICollectiveTaskLayer
from collective.task.setuphandlers import HiddenProfiles
from collective.task.testing import COLLECTIVE_TASK_INTEGRATION_TESTING  # noqa
from plone import api
from plone.base.utils import get_installer
from plone.browserlayer.utils import registered_layers
from Products.DCWorkflow.Transitions import TRIGGER_USER_ACTION
from zope.component import getMultiAdapter

import unittest


class TestInstall(unittest.TestCase):
    """Test installation of collective.task into Plone."""

    layer = COLLECTIVE_TASK_INTEGRATION_TESTING

    def setUp(self):
        """Custom shared utility setup for tests."""
        self.portal = self.layer["portal"]
        self.installer = get_installer(self.portal, self.layer["request"])
        self.ipi = self.installer.is_product_installed

    def test_product_installed(self):
        """Test if collective.task is installed."""
        self.assertTrue(self.ipi("collective.task"))

    def test_uninstall(self):
        """Test if collective.task is cleanly uninstalled."""
        records = (
            "plone.app.querystring.field.assigned_user.title",
            "plone.app.querystring.field.due_date.title",
            "collective.task.parents_fields",
            "plone.bundles/collectivetask.csscompilation",
            "plone.icon.contenttype/task",
            "plone.icon.collective.task-do_to_do",
        )
        for record in records:
            self.assertIsNotNone(api.portal.get_registry_record(record, default=None))
        self.installer.uninstall_product("collective.task")
        self.assertFalse(self.ipi("collective.task"))
        self.assertNotIn(ICollectiveTaskLayer, registered_layers())
        catalog = self.portal.portal_catalog
        for name in ("assigned_user", "assigned_group", "due_date"):
            self.assertNotIn(name, catalog.indexes())
            self.assertNotIn(name, catalog.schema())
        for record in records:
            self.assertIsNone(api.portal.get_registry_record(record, default=None))
        # the tasks stay in the site
        self.assertIn("task", self.portal.portal_types)
        self.assertEqual(self.portal.portal_workflow.getChainForPortalType("task"), ("task_workflow",))
        self.assertIn("collective.task:uninstall", HiddenProfiles().getNonInstallableProfiles())

    def test_uninstall_1(self):
        """Test if collective.task is cleanly uninstalled."""
        self.portal.portal_setup.runAllImportStepsFromProfile(
            "profile-collective.task:uninstall_1.0"
        )

    # browserlayer.xml
    def test_browserlayer(self):
        """Test that ICollectiveTaskLayer is registered."""
        self.assertIn(ICollectiveTaskLayer, registered_layers())

    # types/task.xml, workflows/task_workflow, registry.xml
    def test_icons(self):
        request = self.layer["request"]
        icons = getMultiAdapter((self.portal, request), name="iconresolver")
        self.assertEqual(self.portal.portal_types.task.icon_expr, "string:contenttype/task")
        self.assertEqual(icons.lookup("contenttype/task"), "++plone++bootstrap-icons/list-task.svg")
        transitions = [
            tr
            for tr in self.portal.portal_workflow.task_workflow.transitions.values()
            if tr.trigger_type == TRIGGER_USER_ACTION
        ]
        self.assertEqual(len(transitions), 10)
        for tr in transitions:
            name = f"collective.task-{tr.id}"
            self.assertEqual(tr.actbox_icon, f"%(portal_url)s/@@iconresolver/{name}")
            self.assertEqual(icons.lookup(name), f"++plone++collective.task/{tr.id}.png")
            # served by the resolver URL that imio.actionspanel puts in an img
            view = getMultiAdapter((self.portal, request), name="iconresolver")
            view.publishTraverse(request, name)
            self.assertTrue(b"".join(view()).startswith(b"\x89PNG"))
