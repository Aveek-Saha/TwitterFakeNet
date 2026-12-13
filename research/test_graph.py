"""Graph integrity tests without any private inputs."""
import unittest

import duckdb

from build import ROOT, assemble, family_keys, outside_repo
from publish import validate


class GraphTest(unittest.TestCase):
    def test_directories_and_public_fields(self):
        with self.assertRaises(ValueError):
            outside_repo(ROOT / 'artifacts')
        self.assertEqual(outside_repo(ROOT.parent), ROOT.parent)
        for value in ('story text', 'https://example.org/post', '1234567890', 1234567890):
            with self.assertRaises(ValueError):
                validate({'a': [value]})

    def test_tracking_and_content_parameters(self):
        self.assertEqual(family_keys('www.example.com/x/?utm_source=foo&id=7#top', ''),
                         family_keys('https://example.com/x?id=7', ''))
        self.assertNotEqual(family_keys('example.com/x?id=7', ''), family_keys('example.com/x?id=8', ''))
        self.assertEqual(family_keys('example.com', 'title'), ('example.com', None, None))

    def test_join_and_time_order(self):
        with duckdb.connect() as db:
            db.execute("""
                CREATE TABLE catalog AS SELECT 'a' AS article_id;
                CREATE TABLE links AS SELECT * FROM (VALUES (11,'a'),(12,'a'),(13,'a')) l(tid,article_id);
                CREATE TABLE older AS SELECT * FROM (VALUES (11,11,1,8),(11,22,3,13)) e(root,event_id,user_id,ts);
                CREATE TABLE newer AS SELECT * FROM (VALUES (11,11,1,9),(12,12,1,10),
                   (11,23,4,1),(99,24,5,20)) e(root,event_id,user_id,ts);
                CREATE TABLE extra_originals AS SELECT 'mirror' AS source, 'a' AS article_id,
                    '13' AS tweet_id, '9' AS user_id, '2' AS unix_seconds;
                CREATE TABLE extra_r AS SELECT 'a' AS article_id, '13' AS catalog_tweet_id,
                    '25' AS event_id, '10' AS user_id, '3' AS unix_seconds;
                CREATE TABLE extra_c AS SELECT * FROM extra_r WHERE false;
            """)
            assemble(db)
            self.assertEqual(db.execute('SELECT event_id FROM events ORDER BY ts').fetchall(),
                             [(13,), (25,), (11,), (12,), (22,)])
            self.assertEqual(db.execute('SELECT ts,event_id FROM shares ORDER BY ts').fetchall(),
                             [(2, 13), (9, 11)])


if __name__ == '__main__':
    unittest.main()
