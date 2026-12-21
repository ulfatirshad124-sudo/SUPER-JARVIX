# JARVIX Windows Launcher

A Windows desktop launcher with a red/black theme, rounded window, password gate, masked profile buttons, and a manually triggered GitHub Actions build.

## Build the EXE on GitHub

1. Create a new GitHub repository.
2. Upload the **contents** of this folder (including the `.github` folder).
3. Open the repository's **Actions** tab.
4. Select **Build Windows EXE**.
5. Click **Run workflow**.
6. When the workflow finishes, open its run and download the `JARVIX-Windows-EXE` artifact.
7. Extract the downloaded ZIP to get `JARVIX.exe`.

The workflow is manual-only (`workflow_dispatch`); it does not build on every push.

## App behavior

- Opens the Jarvix YouTube channel in the default browser at startup.
- Shows a password screen. Password: `321`.
- The next page shows all supplied `.reg` files as buttons labelled `-----`.
- Clicking a button asks for confirmation, then asks Windows Registry Editor to import that file.

## Important safety notes

- The password is embedded in the program and is **not secure authentication**; someone inspecting the program can discover it.
- Registry files change Windows settings. Back up the registry or create a restore point before importing anything.
- `Set_Cpu_Priority_Level_1.reg` writes under `HKEY_LOCAL_MACHINE`, so Windows may require administrator approval.
- The app does not silently import registry files. It asks for confirmation first.
- Only run the EXE you built yourself from a repository you trust. Review the source and workflow before building.
