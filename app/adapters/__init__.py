"""Adapters of the services' ports to systems outside the app, such as a payment gateway.

The layers contract places this package between app.api | app.cli and app.services: an adapter
imports the port it implements, and no service imports an adapter (ADR-0034).
"""
