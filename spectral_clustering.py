import numpy as np


class SpectralClustering:

    def __init__(self, clusters=2, sigma=1.0):
        self.clusters = clusters
        self.sigma = sigma

    def similarity_matrix(self, X):
        differences = X[:, None, :] - X[None, :, :]
        squared_distances = np.sum(differences ** 2, axis=2)

        return np.exp(
            -squared_distances / (2 * self.sigma ** 2)
        )

    def laplacian(self, W):
        degrees = np.sum(W, axis=1)

        D_inv_sqrt = np.diag(
            1.0 / np.sqrt(np.maximum(degrees, 1e-12))
        )

        identity = np.eye(len(W))

        return identity - D_inv_sqrt @ W @ D_inv_sqrt

    def kmeans(self, X, max_iterations=100):
        rng = np.random.default_rng(42)

        centers = X[
            rng.choice(len(X), self.clusters, replace=False)
        ].copy()

        for _ in range(max_iterations):
            distances = np.linalg.norm(
                X[:, None, :] - centers[None, :, :],
                axis=2
            )

            labels = np.argmin(distances, axis=1)

            new_centers = centers.copy()

            for i in range(self.clusters):
                points = X[labels == i]

                if len(points) > 0:
                    new_centers[i] = points.mean(axis=0)

            if np.allclose(centers, new_centers):
                break

            centers = new_centers

        return labels

    def fit_predict(self, X):
        W = self.similarity_matrix(X)

        np.fill_diagonal(W, 0)

        L = self.laplacian(W)

        eigenvalues, eigenvectors = np.linalg.eigh(L)

        embedding = eigenvectors[:, :self.clusters]

        norms = np.linalg.norm(
            embedding, axis=1, keepdims=True
        )

        embedding = embedding / np.maximum(norms, 1e-12)

        return self.kmeans(embedding)


if __name__ == "__main__":

    X = np.array([
        [1.0, 1.0],
        [1.2, 0.9],
        [0.8, 1.1],
        [1.1, 1.3],
        [5.0, 5.0],
        [5.2, 4.9],
        [4.8, 5.1],
        [5.1, 5.2],
        [9.0, 1.0],
        [9.2, 0.8],
        [8.8, 1.2],
        [9.1, 1.3]
    ])

    model = SpectralClustering(clusters=3, sigma=1.0)

    labels = model.fit_predict(X)

    print("Spectral Clustering Results")
    print("---------------------------")

    for point, label in zip(X, labels):
        print(f"Point: {point} -> Cluster: {label}")
