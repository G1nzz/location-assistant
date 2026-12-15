"""Run the production signing-bootstrap body against legacy destructive upkeep."""
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def method(source, name):
    start = source.index(name)
    opening = source.index('{', start)
    cursor, depth = opening + 1, 1
    while depth:
        depth += (source[cursor] == '{') - (source[cursor] == '}')
        cursor += 1
    return source[start:cursor].replace('private func', 'func', 1)


STUBS = r'''
import Foundation

enum Fixture { static var databaseFails = false; static var reconciliations = 0 }
enum ExpectedFailure: Error { case database }
final class Keychain {
    static let shared = Keychain()
    var certificate = Data([1, 2, 3])
    var account = Data([4])
    var pairing = Data([5])
    var favorites = Data([6])
}
final class DatabaseManager {
    static let shared = DatabaseManager()
    func start() async throws {
        if Fixture.databaseFails { throw ExpectedFailure.database }
    }
}
enum AppDelegate {
    static func reconcileSelfReinstallationIfNeeded() { Fixture.reconciliations += 1 }
}
final class MaintenanceManager {
    static let shared = MaintenanceManager()
    func performMaintenanceIfNeeded() async {
        Keychain.shared.certificate = Data()
        Keychain.shared.account = Data()
    }
}
func verify(_ value: Bool, _ message: String) {
    if !value { print(message); exit(42) }
}
'''

MAIN = r'''
@main struct SigningBootstrapTests {
    static func main() async throws {
        let key = Keychain.shared
        key.certificate = Data([1, 2, 3]); key.account = Data([4])
        key.pairing = Data([5]); key.favorites = Data([6])

        let owner = BootstrapOwner()
        try await owner.prepareDatabase()
        verify(key.certificate == Data([1, 2, 3]), "Imported private key was deleted during signing bootstrap")
        verify(key.account == Data([4]), "Saved login credentials were deleted during signing bootstrap")
        try await owner.prepareDatabase()
        verify(Fixture.reconciliations == 1, "Reconciliation repeated within one signing session")
        try await BootstrapOwner().prepareDatabase()
        verify(Fixture.reconciliations == 2, "A new coordinator must reconcile staged self-reinstallation")
        verify(key.pairing == Data([5]) && key.favorites == Data([6]), "Bootstrap changed pairing or favorites")

        Fixture.databaseFails = true
        let retry = BootstrapOwner()
        do {
            try await retry.prepareDatabase()
            verify(false, "Database error was hidden")
        } catch ExpectedFailure.database {}
        verify(!retry.databasePrepared, "Failed initialization must remain retryable")
        verify(Fixture.reconciliations == 2, "Reconciliation ran before database initialization succeeded")
        verify(key.certificate == Data([1, 2, 3]) && key.account == Data([4]), "Failed initialization erased credentials")
        Fixture.databaseFails = false
        try await retry.prepareDatabase()
        verify(retry.databasePrepared && Fixture.reconciliations == 3, "Retry did not finish initialization")
        verify(key.certificate == Data([1, 2, 3]), "Retry erased the imported private key")
    }
}
'''


def main():
    coordinator = (ROOT / 'AltStore/LocationAssistant/AssistantSigningCoordinator.swift').read_text(encoding='utf-8')
    bootstrap = method(coordinator, 'private func prepareDatabase()')
    assert 'MaintenanceManager' not in bootstrap, 'Destructive legacy maintenance reintroduced'
    assert 'Keychain.shared.clearAll()' in (ROOT / 'SideStore/MaintenanceManager.swift').read_text(encoding='utf-8'), \
        'Pinned upstream maintenance behavior changed; re-review this regression test'

    baseline = bootstrap.replace(
        'AppDelegate.reconcileSelfReinstallationIfNeeded()',
        'AppDelegate.reconcileSelfReinstallationIfNeeded()\n                await MaintenanceManager.shared.performMaintenanceIfNeeded()',
    )
    build = ROOT / '.build'
    build.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='signing-lifecycle-', dir=build) as temporary:
        directory = Path(temporary)
        for name, implementation, expected in [('legacy', baseline, 42), ('fixed', bootstrap, 0)]:
            source = directory / (name + '.swift')
            owner = 'final class BootstrapOwner { var databasePrepared = false\n' + implementation + '\n}\n'
            source.write_text(STUBS + owner + MAIN, encoding='utf-8')
            executable = directory / name
            subprocess.run(['xcrun', 'swiftc', '-parse-as-library', str(source), '-o', str(executable)], check=True)
            result = subprocess.run([str(executable)], capture_output=True, text=True)
            if result.returncode != expected:
                raise RuntimeError(f'{name} bootstrap returned {result.returncode}, expected {expected}: {result.stdout}{result.stderr}')
            if name == 'legacy':
                assert 'Imported private key was deleted' in result.stdout
    print('Signing bootstrap imported-key preservation, destructive legacy regression, retries and reinitialization passed')


if __name__ == '__main__':
    main()
