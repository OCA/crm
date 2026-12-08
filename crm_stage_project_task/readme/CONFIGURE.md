## Default project

1. Go to **CRM > Configuration > Settings**.
2. In the **CRM** section, set **CRM Stage Default Project**.

Tasks created from stage templates are added to this project.

## Task templates

The **Task Templates** menu is available only in developer (debug) mode.

1. Enable developer mode.
2. Go to **CRM > Configuration > Pipeline > Task Templates**.
3. Click **New**.
4. Enter a name in **Task Name**.
5. Select a stage in **Stage**.
6. Optionally set **Assigned**. Leave it empty to create tasks with no assignee. The current user is only filled in when the template itself is created.
7. Under **Deadline**, choose **Minutes**, **Hours**, **Days**, or **Weeks**, then set the delay. A delay of 0 uses the current date.
8. Save.

## Stage tasks

1. Enable developer mode.
2. Go to **CRM > Configuration > Pipeline > Stages**.
3. Open a stage.
4. Add templates in the template list on the stage form.
5. Optionally enable **Validate Task Completion** so every task of that stage must be Done or Canceled before the lead can move on.
