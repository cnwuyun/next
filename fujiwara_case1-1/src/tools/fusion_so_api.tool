{
  "toolId": "300000343847441",
  "$context": {
    "etag": "16"
  },
  "createdBy": "SCM_IMPL",
  "toolCreatedDate": "2026-12-20",
  "toolCode": "FUSION_SO_API",
  "name": "Fusion Order Management SO API",
  "description": "Oracle Fusion Order Management REST API for importing sales orders from sales order documents. Uses the salesOrdersForOrderHub resource (header created first, then each line).",
  "family": "SCM",
  "product": "ORDER_MANAGEMENT",
  "type": "EXTERNAL_REST",
  "status": "DRAFT",
  "version": 1,
  "userInputRequiredFlag": false,
  "userInputMessage": "",
  "subType": "",
  "namespace": "SCM.ORDER_MANAGEMENT",
  "specification": {
    "customFlag": false,
    "jsonSchemaName": "Tool.spec",
    "jsonSchemaVersion": "1",
    "businessObjectMetadata": {
      "functions": []
    },
    "externalRestMetadata": {
      "endpoints": [
        {
          "description": "Create the sales order header in Oracle Fusion Order Management (salesOrdersForOrderHub). Call this first, before any order line is created.",
          "name": "createSalesOrderHeader",
          "operationType": "POST",
          "parameterDefinitions": [
            {
              "dataType": "String",
              "description": "Sales order number printed on the document; becomes SourceTransactionNumber for duplicate protection.",
              "name": "sourceOrderNumber",
              "isToken": true,
              "location": "body",
              "required": true,
              "requiredLocked": true,
              "source": "placeholder"
            },
            {
              "dataType": "String",
              "description": "Registered Fusion source system code, for example LEG1.",
              "name": "sourceSystem",
              "isToken": true,
              "location": "body",
              "required": true,
              "requiredLocked": true,
              "source": "placeholder"
            },
            {
              "dataType": "String",
              "description": "Buying party (customer) name resolved from the document, or the Fusion account name chosen by the user.",
              "name": "customer",
              "isToken": true,
              "location": "body",
              "required": true,
              "requiredLocked": true,
              "source": "placeholder"
            },
            {
              "dataType": "String",
              "description": "Order transaction type code, for example STANDARD. Optional.",
              "name": "transactionType",
              "isToken": true,
              "location": "body",
              "required": true,
              "requiredLocked": true,
              "source": "placeholder"
            },
            {
              "dataType": "String",
              "description": "Requested ship date from the document header in YYYY-MM-DD format.",
              "name": "requestedShipDate",
              "isToken": true,
              "location": "body",
              "required": true,
              "requiredLocked": true,
              "source": "placeholder"
            }
          ],
          "resourcePath": "/fscmRestApi/resources/latest/salesOrdersForOrderHub",
          "bodyTemplate": "{\"SourceTransactionNumber\":\"{sourceOrderNumber}\",\"SourceTransactionSystem\":\"{sourceSystem}\",\"BuyingPartyName\":\"{customer}\",\"TransactionTypeCode\":\"{transactionType}\",\"RequestedShipDate\":\"{requestedShipDate}\"}",
          "resourceType": "REST",
          "sampleQueries": [],
          "headers": []
        },
        {
          "description": "Add one order line to an existing sales order header that was created by createSalesOrderHeader.",
          "name": "createSalesOrderLine",
          "operationType": "POST",
          "parameterDefinitions": [
            {
              "dataType": "String",
              "description": "Order key returned when the header was created (format: system:sourceTransactionId).",
              "name": "orderNumber",
              "isToken": true,
              "location": "path",
              "required": true,
              "requiredLocked": true,
              "source": "resourcePath"
            },
            {
              "dataType": "String",
              "description": "Item number of the order line, for example NXR-MCU-7016.",
              "name": "productNumber",
              "isToken": true,
              "location": "body",
              "required": true,
              "requiredLocked": true,
              "source": "placeholder"
            },
            {
              "dataType": "Number",
              "description": "Ordered quantity of the line, for example 5000.",
              "name": "orderedQuantity",
              "isToken": true,
              "location": "body",
              "required": true,
              "requiredLocked": true,
              "source": "placeholder"
            },
            {
              "dataType": "Number",
              "description": "Unit selling price of the line, for example 1250.",
              "name": "unitSellingPrice",
              "isToken": true,
              "location": "body",
              "required": true,
              "requiredLocked": true,
              "source": "placeholder"
            },
            {
              "dataType": "String",
              "description": "Requested ship date of the line in YYYY-MM-DD format.",
              "name": "requestedShipDate",
              "isToken": true,
              "location": "body",
              "required": true,
              "requiredLocked": true,
              "source": "placeholder"
            }
          ],
          "resourcePath": "/fscmRestApi/resources/latest/salesOrdersForOrderHub/{orderNumber}/child/lines",
          "bodyTemplate": "{\"ProductNumber\":\"{productNumber}\",\"OrderedQuantity\":{orderedQuantity},\"UnitSellingPrice\":{unitSellingPrice},\"RequestedShipDate\":\"{requestedShipDate}\"}",
          "resourceType": "REST",
          "sampleQueries": [],
          "headers": []
        },
        {
          "description": "Read back a sales order by order key to confirm the registration result.",
          "name": "getSalesOrder",
          "operationType": "GET",
          "parameterDefinitions": [
            {
              "dataType": "String",
              "description": "Order key returned by Fusion at creation.",
              "name": "orderNumber",
              "isToken": true,
              "location": "path",
              "required": true,
              "requiredLocked": true,
              "source": "resourcePath"
            }
          ],
          "resourcePath": "/fscmRestApi/resources/latest/salesOrdersForOrderHub/{orderNumber}",
          "bodyTemplate": "",
          "resourceType": "REST",
          "sampleQueries": [],
          "headers": []
        },
        {
          "description": "Read back all lines of a registered sales order to confirm that every document line was created.",
          "name": "getSalesOrderLines",
          "operationType": "GET",
          "parameterDefinitions": [
            {
              "dataType": "String",
              "description": "Order key returned by Fusion at creation.",
              "name": "orderNumber",
              "isToken": true,
              "location": "path",
              "required": true,
              "requiredLocked": true,
              "source": "resourcePath"
            }
          ],
          "resourcePath": "/fscmRestApi/resources/latest/salesOrdersForOrderHub/{orderNumber}/child/lines",
          "bodyTemplate": "",
          "resourceType": "REST",
          "sampleQueries": [],
          "headers": []
        },
        {
          "description": "Search registered sales orders by q filter, for example SourceTransactionNumber=\"NX-SO-2026-0348\".",
          "name": "listOrderHub",
          "operationType": "GET",
          "parameterDefinitions": [
            {
              "dataType": "String",
              "description": "q filter expression.",
              "name": "q",
              "isToken": true,
              "location": "query",
              "required": true,
              "requiredLocked": true,
              "source": "placeholder"
            }
          ],
          "resourcePath": "/fscmRestApi/resources/latest/salesOrdersForOrderHub?q={q}",
          "bodyTemplate": "",
          "resourceType": "REST",
          "sampleQueries": [],
          "headers": []
        },
        {
          "description": "Look up a customer account by name to resolve the buying party for the sales order header.",
          "name": "findCustomer",
          "operationType": "GET",
          "parameterDefinitions": [
            {
              "dataType": "String",
              "description": "Customer name text from the document.",
              "name": "customerName",
              "isToken": true,
              "location": "query",
              "required": true,
              "requiredLocked": true,
              "source": "placeholder"
            }
          ],
          "resourcePath": "/fscmRestApi/resources/latest/customers?q={customerName}",
          "bodyTemplate": "",
          "resourceType": "REST",
          "sampleQueries": [],
          "headers": []
        }
      ],
      "instanceURL": "https://fa-eqkz-dev20-saasfademo1.ds-fa.oraclepdemos.com",
      "extensionId": "",
      "serviceConnectionId": "",
      "authInfo": {
        "type": "basic",
        "credentialKey": "FAI_REST_TOOL_FUSION_SO_API",
        "userName": "scm_impl"
      }
    },
    "mcpConfig": {
      "credentialId": "",
      "credentialType": "none",
      "instanceURL": "",
      "tools": [],
      "type": "sse"
    },
    "kmConnectorConfig": {
      "connectorReferenceKey": "",
      "externalDocId": "",
      "externalDocVersionId": "",
      "type": "",
      "filters": [],
      "tools": []
    },
    "ragDocumentMetadata": {
      "authorization": {},
      "content": {},
      "contentArray": []
    },
    "sourceObjectCode": "",
    "uiInput": {
      "responseSpec": "",
      "uiPatternSpec": "",
      "uiPatternType": "",
      "userInputType": ""
    }
  },
  "restTool": [],
  "deepLinkTool": [],
  "retrievalDocuments": [],
  "messageDeliveryOptions": []
}
