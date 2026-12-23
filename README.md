### BB ClassCapacity

This App Is used to Track How Many students in the class

### Installation

You can install this app using the [bench](https://github.com/frappe/bench) CLI:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch develop
bench install-app bb_classcapacity
```

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/bb_classcapacity
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

### License

mit

## Class Capacity app (`/class-capacity`)

Installable mobile web app (PWA) to see each classroom's benches, how many students sit at
2 or 4 per bench, and which standard / batch / gender uses the room on which days and times
(individual or combined classes).

- **Roles:** `Class Capacity Manager` adds and changes rooms and classes; `Class Capacity User` can only view. System Manager can do everything.
- **Student counts** come live from the tuition site (`bbacademy`) through
  `bb_tution_management.bb_academy.data_api.get_student_counts` (counts only, no names).
  Set the URL / API key / secret in **Class Capacity Settings** (prefilled from Inventory Settings on install).
- **Frontend:** `cd frontend && yarn install && yarn build`. Icons: `../../env/bin/python frontend/scripts/make_icons.py`.
- **Tests:** `../../env/bin/python -m unittest bb_classcapacity.tests.test_capacity`
