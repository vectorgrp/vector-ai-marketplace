# Extending the template in Expert View

Which resource kinds and methods exist is template data: SOVD class templates, their Used SOVD Methods, their components. Editing it needs `expertView=true`; without it `write_cdd` answers `LOCKED_BY_RIGHTS` "creating a class template is a template-layer edit, which is an Expert-view edit; this call has Standard-view rights; ...". Ask the user before every such call, and say that the change affects every document derived from this template layer.

## New class template

1. `use_candela`; `write_cdd fileName=<cdd> guidanceFor="Class Templates"`.
2. Ask for Expert View.
3. Create the class template with `Qualifier`, `Name`, `Spec` and a method template with `HTTP Method` (fixed from creation).
4. In a separate Modify, set `Convention` and the components. `Response Components:` inside a `Create:` entry is dropped without a message; in a Modify it works.
5. Support the class in each variant that needs it (`Variants:` / `SOVD Classes:`).
6. Create instances (recipe 2 in [SKILL.md](../SKILL.md)).
7. Re-read: `read_cdd regex="Qualifier: <qualifier>" entityTypes=["ClassTemplates"] depths=["Data","ClassTemplateDetails"]`.

Done when the read-back shows the convention, the components under `Shared Proxy Comps:` with their `Components:` mapping, and an instance with typed rows. Full calls: [examples.md](examples.md) E6.

## Components for a method

A method has a telegram table only if its method template has a request or response component. In the shipped template `Configuration Parameters` has none: "'ALKConfig' has no 'Structure [Data]' telegram table".

- The GET response and the PUT request each need a component with its own Name. A second `Name: Parameters` is `NAME_COLLISION` "another shared comp of this class template is already named 'Parameters'".
- Every instance of the class gains the new, empty tables, in the shipped template also `ALK Config`. Tell the user.
- Reference a new component by `Name`. A row `Request Components: [{Qualifier: Default_Name_Comp}]` fails with `INTERNAL` "... first invalid key: "Name"".

## Rules of class templates

- Class type `Log` and `Fault Memory` are singletons: the instance has the class template's Name and Qualifier and no class of its own. `Singleton` cannot change while instances exist.
- Changing `Spec` moves the instances along. Deleting a class template removes its classes and instances in every layer.
- A PUT method of an Operation needs a `Capability` unique in its class template: Stop, Execute, Freeze, Reset or free text. In ASAM SOVD V1.0.0 (6.9.4) PUT carries execute, freeze and reset, while stop is a DELETE on the execution.
- A `Category` is frozen once the Used SOVD Method is in use; the HTTP method from creation.
- `Convention: required` makes the method mandatory in every instance; this is not the method's own `Required` flag.
- Not writable: a class template's Description, a method's Name and Semantics; free-text class types (`Spec: modes` is `INVALID_VALUE`).
- A Template Data Upgrade (editor or command line, since 26) carries SOVD class templates into existing documents; see help page `30-features/document-upgrade/template-data-upgrade`.
