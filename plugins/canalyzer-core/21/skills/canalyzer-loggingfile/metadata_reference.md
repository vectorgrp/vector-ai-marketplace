# GetStatisticsAndMetadata - Metadata Content Description

- Three basic types are predefined: General, Identity, Channel. Other user-defined types are possible and listed under "Other Metadata", also in XML format.
- Each type is returned as XML; XML-specific special characters may still be escaped in the return value.

## General Metadata
- `<general_properties>`: basic conditions under which the logging file was created.
- `<application_properties>`: user-defined fields.
- `<configuration>`: file name/path of the configuration the logging file was created with.
- `<user>`: user and computer that created the log file.
- `<application>`: application the log file was created with.
- `<description>`: free-text additional information.

## Identity Metadata
- `<identity>`: root tag; identifies the process under which the logging file was created.
- `<general_identity>`: basic process identification info.
- `<identity_properties>`: user-defined fields.
- `<measurement>`: measurement UUID identifying the measurement during which the log file was created.
- `<block>`: identifies the unit ("block") within the application that created the log file.
- `<sequence>`: sequence number during which the log file was created (e.g. within a test unit containing multiple test sequences).

## Channel Metadata
- `<channels>`: root tag; collection of all channels in the configuration the logging file was created with.
- `<channel>`: description of a single channel.
- `<databases>`: collection of all databases used on the containing channel.
- `<database>`: description of a single database used on the containing channel.
- `<channel_properties>`: user-defined fields.
