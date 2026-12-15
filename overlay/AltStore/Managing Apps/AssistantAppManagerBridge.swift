import CoreData
import UIKit

/// Keeps the assistant's self-refresh entry point while delegating all signing,
/// install and device-communication work to the pinned SideStore engine.
extension AppManager {
    @discardableResult
    func refreshSelfForAssistant(
        _ installedApp: InstalledApp,
        presentingViewController: UIViewController,
        completion: @escaping (Result<InstalledApp, Error>) -> Void
    ) -> RefreshGroup {
        let dbContext = DatabaseManager.shared.persistentContainer.newBackgroundContext()
        let group = RefreshGroup(dbContext: dbContext)
        let bundleIdentifier = installedApp.bundleIdentifier
        let appName = installedApp.name
        let objectID = installedApp.objectID

        // Install the callback before loading the cross-context Core Data object
        // and before starting the asynchronous refresh, including fast failures.
        group.completionHandler = { results in
            completion(results[bundleIdentifier] ?? .failure(OperationError.appNotFound(name: appName)))
        }

        var app: InstalledApp?
        var fetchError: Error?
        dbContext.performAndWait {
            do {
                app = try dbContext.existingObject(with: objectID) as? InstalledApp
            } catch {
                fetchError = error
            }
        }

        guard let app else {
            let error = fetchError ?? OperationError.appNotFound(name: appName)
            group.error = error
            group.completionHandler?([bundleIdentifier: .failure(error)])
            return group
        }

        return self.refresh(
            [app],
            presentingViewController: presentingViewController,
            dbContext: dbContext,
            group: group
        )
    }
}
