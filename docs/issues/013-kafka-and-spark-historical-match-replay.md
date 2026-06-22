# Kafka and Spark Historical Match Replay

## Parent

[Weather, Environment, and Performance PRD](../PRD.md)

## Goal

Stream Replay Minute records through Kafka and process them with Spark so the project demonstrates the required streaming data pipeline.

## Work

- Configure Kafka connection using environment variables from the Client Brief.
- Write a producer that sends Replay Minute records to the `football.match_replay` topic.
- Configure Spark connection using environment variables from the Client Brief.
- Read Replay Minute events from Kafka with Spark.
- Transform the stream into replay outputs such as score timeline, weather timeline, goal events, and current Match State.
- Persist Spark replay outputs in a reproducible processed-data location.
- Add `notebooks/013_kafka_spark_historical_match_replay.ipynb` showing the streaming replay.
- Document any VPN or cluster steps needed to run the smoke test.

## Done when

- [ ] Replay Minute records can be produced to Kafka.
- [ ] Spark can read Replay Minute records from Kafka.
- [ ] Replay outputs include score timeline, weather timeline, goal events, and current Match State.
- [ ] Spark replay outputs are persisted and can be loaded back.
- [ ] `notebooks/013_kafka_spark_historical_match_replay.ipynb` shows the replay stream result.
- [ ] The code does not hard-code real group numbers or passwords.
- [ ] A cluster smoke test is documented for VPN-connected execution.

## Depends on

- [Historical Match Replay Minute Builder](012-historical-match-replay-minute-builder.md)
